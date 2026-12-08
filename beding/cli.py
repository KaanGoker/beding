"""Command line: beding fetch | review | run | score | recheck | errors."""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from dataclasses import asdict
from pathlib import Path

from beding import data, errors, page, review, score
from beding.baseline import keyword_review
from beding.common import Contract

RUNS = Path("results/runs")


def _slug(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9._]+", "_", s).strip("_")


def _run_path(system: str, split: str) -> Path:
    return RUNS / f"{system}-{split}.jsonl"


def model_system(model: str, mode: str, prompt: str) -> str:
    """Run name of a model run: <model>-<mode>-<prompt>. The v1 dev runs predate the prompt tag."""
    return f"{_slug(model)}-{mode}-{prompt}"


def _contract_from(arg: str, split: str) -> Contract:
    p = Path(arg)
    if p.is_file():
        return Contract(p.stem, p.read_text(encoding="utf-8"))
    contracts, _ = data.load_split(split)
    for c in contracts:
        if c.id == arg:
            return c
    sys.exit(f"No file and no {split} contract named {arg!r}")


def cmd_fetch(a) -> None:
    data.fetch(a.data)
    print(f"CUAD is in {a.data}/")


def cmd_review(a) -> None:
    clauses = data.load_clauses()
    contract = _contract_from(a.contract, a.split)
    client = review.OllamaClient(a.model, num_ctx=a.num_ctx)
    findings, seconds, _ = review.review_contract(contract, clauses, client, a.mode, a.prompt)
    print(review.render_table(contract, findings, clauses))
    print(f"{seconds:.1f} seconds, model {a.model}, mode {a.mode}, prompt {a.prompt}")


def _keyword_run(contracts, clauses, out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        for c in contracts:
            t0 = time.perf_counter()
            findings = keyword_review(c, clauses)
            seconds = time.perf_counter() - t0
            for f in findings:
                fh.write(json.dumps({**asdict(f), "type": "finding"}, ensure_ascii=False) + "\n")
            fh.write(json.dumps({"contract_id": c.id, "seconds": round(seconds, 4), "type": "timing"}) + "\n")


def cmd_run(a) -> None:
    contracts, _ = data.load_split(a.split)
    if a.limit:
        contracts = contracts[: a.limit]
    clauses = data.load_clauses()
    if a.system == "keyword":
        out = Path(a.out) if a.out else _run_path("keyword", a.split)
        _keyword_run(contracts, clauses, out)
        print(f"{len(contracts)} contracts -> {out}")
        return
    out = Path(a.out) if a.out else _run_path(model_system(a.model, a.mode, a.prompt), a.split)
    client = review.OllamaClient(a.model, num_ctx=a.num_ctx)
    total = len(contracts)
    count = [0]

    def progress(cid: str, seconds: float, n: int) -> None:
        count[0] += 1
        print(f"[{count[0]}] {seconds:6.1f}s {n:3d} quotes  {cid}", flush=True)

    res = review.run(contracts, clauses, client, a.mode, out, progress, a.prompt)
    print(f"{res['reviewed']} reviewed, {res['skipped']} already done, of {total} -> {out}")


def cmd_score(a) -> None:
    _, labels = data.load_split(a.split)
    paths = {}
    for item in a.runs:
        name, _, path = item.partition("=")
        if not path:
            name, path = Path(item).stem, item
        paths[name] = path
    results = score.score_files(paths, labels)
    md = score.to_markdown(results)
    print(md)
    if a.out:
        Path(a.out).write_text(md, encoding="utf-8")
        Path(a.out).with_suffix(".json").write_text(json.dumps(results, indent=2), encoding="utf-8")


def cmd_recheck(a) -> None:
    src = Path(a.run)
    out = Path(a.out) if a.out else src.with_name(src.stem + ".recheck" + src.suffix)
    contracts, _ = data.load_split(a.split)
    texts = {c.id: c.text for c in contracts}
    findings, _ = score.load_run(src)
    new = review.recheck(texts, findings)
    by_contract: dict[str, list] = {}
    for f in new:
        by_contract.setdefault(f.contract_id, []).append(f)
    lines, written = [], set()

    def emit(cid: str) -> None:
        if cid not in written:
            written.add(cid)
            lines.extend(json.dumps({**asdict(f), "type": "finding"}, ensure_ascii=False)
                         for f in by_contract.get(cid, []))

    for raw in src.read_text(encoding="utf-8").splitlines():
        if not raw.strip():
            continue
        obj = json.loads(raw)
        if obj.get("type") == "timing":
            emit(obj["contract_id"])
            lines.append(raw)
    for cid in by_contract:  # findings of a contract without a timing line
        emit(cid)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    before = sum(f.verified for f in findings)
    print(f"verified before {before}, after {sum(f.verified for f in new)} "
          f"(findings {len(findings)} -> {len(new)}) -> {out}")


def cmd_errors(a) -> None:
    contracts, labels = data.load_split(a.split)
    texts = {c.id: c.text for c in contracts}
    findings, _ = score.load_run(a.run)
    md = errors.error_sample(findings, labels, texts, n=a.n, seed=a.seed)
    if a.out:
        Path(a.out).write_text(md, encoding="utf-8")
        print(f"error review -> {a.out}")
    else:
        print(md)


def cmd_page(a) -> None:
    example = a.example
    if not example:
        lines = Path("results/example_contracts.txt").read_text(encoding="utf-8").splitlines()
        example = next((x.strip() for x in lines if x.strip()), None)
    out = page.write_page(a.out, split=a.split, model_run=a.model_run, keyword_run=a.keyword_run,
                          example=example, model_tag=a.model)
    print(f"page -> {out}")


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(prog="beding", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("fetch", help="download CUAD v1 into data/")
    p.add_argument("--data", default="data")
    p.set_defaults(func=cmd_fetch)

    def model_args(p):
        p.add_argument("--model", default=review.FROZEN_MODEL, help="Ollama model tag")
        p.add_argument("--mode", choices=review.MODES, default=review.FROZEN_MODE)
        p.add_argument("--num-ctx", type=int, default=review.FROZEN_NUM_CTX)
        p.add_argument("--prompt", choices=list(review.PROMPTS), default=review.FROZEN_PROMPT,
                       help="prompt version")

    p = sub.add_parser("review", help="review one contract and print its table")
    p.add_argument("contract", help="a .txt file or a CUAD contract title")
    p.add_argument("--split", default="test")
    model_args(p)
    p.set_defaults(func=cmd_review)

    p = sub.add_parser("run", help="review a split into a run file")
    p.add_argument("system", choices=["keyword", "model"])
    p.add_argument("--split", choices=["dev", "test", "train"], default="dev")
    p.add_argument("--limit", type=int, default=0)
    p.add_argument("--out", default=None)
    model_args(p)
    p.set_defaults(func=cmd_run)

    p = sub.add_parser("score", help="score run files against the labels of a split")
    p.add_argument("runs", nargs="+", help="run files, optionally name=path")
    p.add_argument("--split", choices=["dev", "test", "train"], default="dev")
    p.add_argument("--out", default=None, help="write the Markdown (and a .json) here")
    p.set_defaults(func=cmd_score)

    p = sub.add_parser("recheck", help="run the quote check again on a run file, write a new run file")
    p.add_argument("run", help="run file")
    p.add_argument("--split", choices=["dev", "test"], required=True)
    p.add_argument("--out", default=None, help="default: the run path with .recheck before .jsonl")
    p.set_defaults(func=cmd_recheck)

    p = sub.add_parser("errors", help="Markdown sample of misses and unmatched quotes for a run")
    p.add_argument("run", help="run file")
    p.add_argument("--split", choices=["dev", "test"], required=True)
    p.add_argument("--n", type=int, default=20)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--out", default=None)
    p.set_defaults(func=cmd_errors)

    p = sub.add_parser("page", help="write the one static results page")
    p.add_argument("--split", choices=["dev", "test"], required=True)
    p.add_argument("--model-run", required=True)
    p.add_argument("--keyword-run", required=True)
    p.add_argument("--example", default=None, help="contract title (default: first line of results/example_contracts.txt)")
    p.add_argument("--model", default=review.FROZEN_MODEL, help="model tag shown in the table")
    p.add_argument("--out", default="docs/index.html")
    p.set_defaults(func=cmd_page)

    a = ap.parse_args(argv)
    a.func(a)


if __name__ == "__main__":
    main()
