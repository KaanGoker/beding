"""Review one contract with a local model: chunk, ask, check each quote, merge.

The model runs in Ollama on the same machine. Every call goes through a
transport callable, so tests (and other hosts) can swap the HTTP layer.
"""
from __future__ import annotations

import json
import os
import re
import time
from dataclasses import asdict
from functools import lru_cache
from pathlib import Path
from typing import Callable

from beding.common import CLAUSE_TYPES, Contract, Finding

# The prompts (one is frozen on the dev set; printed in the README)

MAX_QUOTE_WORDS = 150

PER_TYPE_SYSTEM = """You read an excerpt of a contract and find clauses of one type.

Clause type: {name}
Definition: {description}{not_this}

Return the exact sentences of the excerpt that are a clause of this type. Copy each one word for word from the excerpt, at most 150 words each. Return nothing else. If the excerpt has no such clause, return an empty list.

Answer in JSON: {{"quotes": ["..."]}}"""

ALL_TYPES_SYSTEM = """You read an excerpt of a contract and find clauses of these types.

{definitions}

Return the exact sentences of the excerpt that are a clause of one of these types, each with its type. Copy each one word for word from the excerpt, at most 150 words each. Return nothing else. If the excerpt has no such clause, return an empty list.

Answer in JSON: {{"clauses": [{{"type": "...", "quote": "..."}}]}}"""

ALL_TYPES_DEFINITION = "Clause type: {name}\nDefinition: {description}{not_this}"

USER_MESSAGE = "Contract excerpt:\n\n{excerpt}"

# v2: per type, the neighbours CUAD labels as other categories (each one checked
# against the train labels; the counts are in results/FREEZE.md).
NOT_THIS_V2 = {
    "Change of Control": [
        'A definition of the term, such as "Change of Control" means ... or has the meaning set forth in ...',
        "An assignment clause that asks consent or notice to assign but names no merger, acquisition, "
        "sale of the business or change of control (that is Anti-Assignment).",
        "A clause that the agreement binds the parties' successors and assigns.",
        "Termination for insolvency, bankruptcy, receivership or liquidation.",
    ],
    "Anti-Assignment": [
        "A license grant that calls the license non-transferable or non-assignable (that is Non-Transferable License).",
        "A clause that the agreement binds or benefits the parties' successors and assigns, "
        "with no consent or notice to assign.",
        "Consent or approval for anything other than assigning or transferring the agreement or rights under it, "
        "such as using marks or materials, moving equipment or insurance.",
    ],
    "Exclusivity": [
        'The word "exclusive" for a remedy, jurisdiction, venue, liability, or ownership of property '
        "or intellectual property.",
        "A non-exclusive license, right or appointment.",
        "A promise not to challenge or sue over the other party's intellectual property (that is Covenant Not to Sue).",
    ],
    "Non-Compete": [
        "Export rules, or limits on the countries or territory where licensed or supplied products may be sold or used.",
        "A statement that nothing in the agreement limits a party's right to compete or do other business.",
    ],
}

# v3: v2 plus definitions for every type, insolvency for Anti-Assignment and
# territory limits for Exclusivity (also checked against the train labels).
_DEFINITION = 'A definition of a term, such as "Exclusive" means ...'
NOT_THIS_V3 = {
    "Change of Control": NOT_THIS_V2["Change of Control"],
    "Anti-Assignment": NOT_THIS_V2["Anti-Assignment"] + [
        _DEFINITION,
        "Insolvency events, such as an assignment for the benefit of creditors.",
    ],
    "Exclusivity": NOT_THIS_V2["Exclusivity"] + [
        _DEFINITION,
        "Limits on selling outside the territory or field.",
    ],
    "Non-Compete": NOT_THIS_V2["Non-Compete"] + [_DEFINITION],
}

PROMPTS = {
    "v1": {"not_this": {}},
    "v2": {"not_this": NOT_THIS_V2},
    "v3": {"not_this": NOT_THIS_V3},
}

# The frozen setup: the CLI defaults. See results/FREEZE.md.
FROZEN_MODEL = "gemma4:e4b-it-qat"
FROZEN_MODE = "per_type"
FROZEN_NUM_CTX = 4096
FROZEN_PROMPT = "v3"


def _prompt(prompt: str) -> dict:
    if prompt not in PROMPTS:
        raise ValueError(f"prompt must be one of {tuple(PROMPTS)}")
    return PROMPTS[prompt]


def not_this_block(name: str, prompt: str = FROZEN_PROMPT) -> str:
    """The "Not this type:" lines of a clause type, with a leading blank line; empty if there are none."""
    items = _prompt(prompt)["not_this"].get(name, [])
    if not items:
        return ""
    return "\n\nNot this type:\n" + "\n".join(f"- {x}" for x in items)


PER_TYPE_SCHEMA = {
    "type": "object",
    "properties": {"quotes": {"type": "array", "items": {"type": "string"}}},
    "required": ["quotes"],
}


def all_types_schema(names: list[str]) -> dict:
    return {
        "type": "object",
        "properties": {
            "clauses": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "type": {"type": "string", "enum": list(names)},
                        "quote": {"type": "string"},
                    },
                    "required": ["type", "quote"],
                },
            }
        },
        "required": ["clauses"],
    }


def per_type_messages(clause: dict, excerpt: str, prompt: str = FROZEN_PROMPT) -> list[dict]:
    system = PER_TYPE_SYSTEM.format(name=clause["name"], description=clause["description"].strip(),
                                    not_this=not_this_block(clause["name"], prompt))
    return [
        {"role": "system", "content": system},
        {"role": "user", "content": USER_MESSAGE.format(excerpt=excerpt)},
    ]


def all_types_messages(clauses: list[dict], excerpt: str, prompt: str = FROZEN_PROMPT) -> list[dict]:
    definitions = "\n\n".join(
        ALL_TYPES_DEFINITION.format(name=c["name"], description=c["description"].strip(),
                                    not_this=not_this_block(c["name"], prompt))
        for c in clauses
    )
    return [
        {"role": "system", "content": ALL_TYPES_SYSTEM.format(definitions=definitions)},
        {"role": "user", "content": USER_MESSAGE.format(excerpt=excerpt)},
    ]


# Chunks

_WORD = re.compile(r"\S+")
_PARAGRAPH_BREAK = re.compile(r"\n[^\S\n]*\n")


def chunk(text: str, words: int = 1200, overlap: int = 200) -> list[tuple[int, int]]:
    """Split text into char ranges of about `words` words, `overlap` words shared.

    The first range starts at 0 and the last ends at len(text), so the ranges
    cover the whole text. A chunk ends at a paragraph break, else a line break,
    found in the last tenth of the word budget; else exactly at the budget.
    """
    if words <= overlap or overlap < 0:
        raise ValueError("words must be larger than overlap, overlap at least 0")
    spans = [(m.start(), m.end()) for m in _WORD.finditer(text)]
    n = len(spans)
    if n <= words:
        return [(0, len(text))]
    window = max(1, min(words // 10, words - overlap - 1))
    out: list[tuple[int, int]] = []
    s = 0
    while True:
        start = 0 if s == 0 else spans[s][0]
        limit = s + words  # exclusive word index at the budget
        if limit >= n:
            out.append((start, len(text)))
            return out
        end_idx = _break_before(text, spans, max(s + 1, limit - window), limit)
        out.append((start, spans[end_idx - 1][1]))
        s = end_idx - overlap


def _break_before(text: str, spans: list[tuple[int, int]], lo: int, hi: int) -> int:
    """Latest word index k in [lo, hi] whose preceding gap is a paragraph break, else a line break, else hi."""
    line = None
    for k in range(hi, lo - 1, -1):
        gap = text[spans[k - 1][1]:spans[k][0]]
        if _PARAGRAPH_BREAK.search(gap):
            return k
        if line is None and "\n" in gap:
            line = k
    return line if line is not None else hi


# The quote check

_QUOTE_MAP = {
    "\u201c": '"', "\u201d": '"', "\u201e": '"', "\u201f": '"', "\u2033": '"',
    "\u2018": "'", "\u2019": "'", "\u201a": "'", "\u201b": "'", "\u2032": "'",
}
_QUOTE_MARKS = "\"'\u201c\u201d\u201e\u201f\u2018\u2019\u201a\u201b"


_LAYOUT_RUN = re.compile(r"\s*[-_=*]{3,}\s*")
_SPLIT_HYPHEN = re.compile(r"(?<=[^\W\d_])-\s+(?=[a-z])")


def _replace(out: list[str], index: list[int], rx: re.Pattern, keep: Callable[[re.Match], str]
             ) -> tuple[list[str], list[int]]:
    """Apply a regex to the joined `out`; `keep(m)` is the text that replaces a match.

    Replacement characters map to the original index of the first char of the
    match, except that a replacement which starts like the match keeps the
    index of each char it keeps.
    """
    s = "".join(out)
    new_out: list[str] = []
    new_idx: list[int] = []
    pos = 0
    for m in rx.finditer(s):
        new_out += out[pos:m.start()]
        new_idx += index[pos:m.start()]
        rep = keep(m)
        if rep:
            # the kept chars are a subsequence of the match; find each one's original index
            # (a space that replaces a run with no whitespace in it maps to the run's first char)
            j = m.start()
            for ch in rep:
                k = s.find(ch, j, m.end())
                new_out.append(ch)
                if k == -1:
                    new_idx.append(index[min(j, m.end() - 1)])
                else:
                    new_idx.append(index[k])
                    j = k + 1
        pos = m.end()
    new_out += out[pos:]
    new_idx += index[pos:]
    return new_out, new_idx


def normalise(s: str) -> tuple[str, list[int]]:
    """Make the text of a contract and a quote comparable.

    Collapses whitespace runs to one space, straightens quotes, removes layout
    lines (3 or more of - _ = *, with the whitespace around them collapsed to
    one space) and joins "non- assignable" to "non-assignable".
    Returns the normalised string and, for each of its characters, the index
    of the original character it came from (a collapsed run maps to its first char).
    """
    out: list[str] = []
    index: list[int] = []
    in_space = False
    for i, ch in enumerate(s):
        if ch.isspace():
            if not in_space:
                out.append(" ")
                index.append(i)
                in_space = True
            continue
        in_space = False
        out.append(_QUOTE_MAP.get(ch, ch))
        index.append(i)
    # a layout run becomes one space; at either end of the string it just goes
    n = len(out)
    out, index = _replace(out, index, _LAYOUT_RUN,
                          lambda m: "" if m.start() == 0 or m.end() == n else " ")
    out, index = _replace(out, index, _SPLIT_HYPHEN, lambda m: "-")
    return "".join(out), index


_normalised_text = lru_cache(maxsize=8)(normalise)  # one contract is checked many times


def _candidates(quote: str) -> list[str]:
    """The quote as given, then without surrounding quote marks the model may add."""
    first = quote.strip()
    out = [first]
    if len(first) >= 2 and first[0] in _QUOTE_MARKS and first[-1] in _QUOTE_MARKS:
        out.append(first[1:-1].strip())
    out.append(first.strip(_QUOTE_MARKS + " \t\r\n").strip())
    seen, uniq = set(), []
    for c in out:
        if c and c not in seen:
            seen.add(c)
            uniq.append(c)
    return uniq


def find_quote(text: str, quote: str, hint: tuple[int, int] | None = None) -> tuple[int, int] | None:
    """Exact offsets of `quote` in `text` after normalising both, or None.

    With several matches, one fully inside `hint` wins, then one overlapping it,
    then the first in the text.
    """
    norm_text, index = _normalised_text(text)
    for cand in _candidates(quote):
        norm_quote = normalise(cand)[0]
        if not norm_quote:
            continue
        hits = []
        pos = norm_text.find(norm_quote)
        while pos != -1:
            start = index[pos]
            end = index[pos + len(norm_quote) - 1] + 1
            hits.append((start, end))
            pos = norm_text.find(norm_quote, pos + 1)
        if hits:
            return _pick(hits, hint)
    return None


def _pick(hits: list[tuple[int, int]], hint: tuple[int, int] | None) -> tuple[int, int]:
    if hint is not None:
        lo, hi = hint
        for s, e in hits:
            if lo <= s and e <= hi:
                return (s, e)
        for s, e in hits:
            if s < hi and e > lo:
                return (s, e)
    return hits[0]


# The Ollama client


class PromptTooLong(RuntimeError):
    """The prompt filled the context window, so Ollama may have cut it."""


Transport = Callable[[str, dict, float], dict]


def requests_transport(url: str, payload: dict, timeout: float) -> dict:
    import requests

    r = requests.post(url, json=payload, timeout=timeout)
    r.raise_for_status()
    return r.json()


class OllamaClient:
    def __init__(self, model: str, host: str | None = None, num_ctx: int = 8192,
                 transport: Transport | None = None, timeout: float = 600.0, seed: int = 42):
        self.model = model
        self.host = (host or os.environ.get("OLLAMA_HOST") or "http://localhost:11434").rstrip("/")
        if "://" not in self.host:
            self.host = "http://" + self.host
        self.num_ctx = num_ctx
        self.transport = transport or requests_transport
        self.timeout = timeout
        self.seed = seed

    def payload(self, messages: list[dict], schema: dict) -> dict:
        return {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "think": False,
            "format": schema,
            "options": {"temperature": 0, "seed": self.seed, "num_ctx": self.num_ctx},
        }

    def chat(self, messages: list[dict], schema: dict) -> tuple[dict, dict]:
        resp = self.transport(f"{self.host}/api/chat", self.payload(messages, schema), self.timeout)
        prompt_tokens = resp.get("prompt_eval_count")
        if prompt_tokens is None:
            raise PromptTooLong("Ollama gave no prompt_eval_count, so the prompt length cannot be checked")
        if prompt_tokens >= self.num_ctx:
            raise PromptTooLong(f"prompt used {prompt_tokens} tokens of num_ctx {self.num_ctx}; it may have been cut")
        if resp.get("done_reason") == "length":
            raise PromptTooLong(f"answer stopped at the context limit (num_ctx {self.num_ctx})")
        content = resp.get("message", {}).get("content", "")
        try:
            parsed = json.loads(content)
        except json.JSONDecodeError as e:
            raise ValueError(f"model answer is not JSON: {content[:200]!r}") from e
        meta = {
            "prompt_eval_count": prompt_tokens,
            "eval_count": resp.get("eval_count"),
            "total_duration": resp.get("total_duration"),
        }
        return parsed, meta


# Reviewing a contract

MODES = ("per_type", "all_types")


def review_contract(contract: Contract, clauses: list[dict], client, mode: str = "per_type",
                    prompt: str = FROZEN_PROMPT) -> tuple[list[Finding], float, list[dict]]:
    """Findings for one contract, wall seconds, and one meta dict per model call."""
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}")
    _prompt(prompt)
    names = [c["name"] for c in clauses]
    text = contract.text
    t0 = time.perf_counter()
    raw: list[tuple[str, str, tuple[int, int]]] = []  # (type, quote, chunk range)
    calls: list[dict] = []
    for rng in chunk(text):
        excerpt = text[rng[0]:rng[1]]
        if mode == "per_type":
            for c in clauses:
                parsed, meta = client.chat(per_type_messages(c, excerpt, prompt), PER_TYPE_SCHEMA)
                quotes = parsed.get("quotes", []) if isinstance(parsed, dict) else []
                raw += [(c["name"], q, rng) for q in quotes if isinstance(q, str)]
                calls.append({"contract_id": contract.id, "chunk": list(rng), "clause_type": c["name"], **meta})
        else:
            parsed, meta = client.chat(all_types_messages(clauses, excerpt, prompt), all_types_schema(names))
            items = parsed.get("clauses", []) if isinstance(parsed, dict) else []
            for it in items:
                if isinstance(it, dict) and it.get("type") in names and isinstance(it.get("quote"), str):
                    raw.append((it["type"], it["quote"], rng))
            calls.append({"contract_id": contract.id, "chunk": list(rng), "clause_type": "all", **meta})
    findings = _check_and_merge(contract, names, raw)
    return findings, time.perf_counter() - t0, calls


def _check_and_merge(contract: Contract, names: list[str],
                     raw: list[tuple[str, str, tuple[int, int] | None]]) -> list[Finding]:
    text = contract.text
    spans: dict[str, list[tuple[int, int]]] = {n: [] for n in names}
    unverified: dict[str, list[str]] = {n: [] for n in names}
    for ctype, quote, rng in raw:
        if not quote.strip():
            continue
        hit = find_quote(text, quote, hint=rng)
        if hit is None:
            if quote not in unverified[ctype]:
                unverified[ctype].append(quote)
        else:
            spans[ctype].append(hit)
    out: list[Finding] = []
    for n in names:
        for s, e in _merge(spans[n]):
            out.append(Finding(contract.id, n, text[s:e], s, e, True))
        for q in unverified[n]:
            out.append(Finding(contract.id, n, q, None, None, False))
    return out


def _merge(spans: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Union of spans that overlap or touch (next start <= current end)."""
    merged: list[list[int]] = []
    for s, e in sorted(spans):
        if merged and s <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])
    return [(s, e) for s, e in merged]


def recheck(contract_texts: dict[str, str], findings: list[Finding]) -> list[Finding]:
    """Run the quote check again on every finding of a run and merge again.

    Verified findings carry the original slice as quote, so they verify again.
    A run file has no chunk range, so the first match counts. Findings of a
    contract without a text are kept as they are.
    """
    by_contract: dict[str, list[Finding]] = {}
    for f in findings:
        by_contract.setdefault(f.contract_id, []).append(f)
    out: list[Finding] = []
    for cid, fs in by_contract.items():
        if cid not in contract_texts:
            out += fs
            continue
        names = list(CLAUSE_TYPES) + [n for n in dict.fromkeys(f.clause_type for f in fs) if n not in CLAUSE_TYPES]
        raw = [(f.clause_type, f.quote, None) for f in fs]
        out += _check_and_merge(Contract(cid, contract_texts[cid]), names, raw)
    return out


# A run over many contracts


def calls_path_for(out_path: str | Path) -> Path:
    """The per call log of a run: results/runs/calls/<run name>."""
    p = Path(out_path)
    return p.parent / "calls" / p.name


def _completed(out_path: Path) -> set[str]:
    """Contract ids with a timing line. Lines of unfinished contracts and broken lines are removed."""
    if not out_path.exists():
        return set()
    raw = out_path.read_text(encoding="utf-8")
    rows, bad = [], 0
    for line in raw.splitlines():
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            bad += 1
    done = {r["contract_id"] for r in rows if r.get("type") == "timing"}
    keep = [r for r in rows if r.get("contract_id") in done]
    if bad or len(keep) != len(rows) or (raw and not raw.endswith("\n")):
        out_path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in keep), encoding="utf-8")
    return done


def run(contracts: list[Contract], clauses: list[dict], client, mode: str, out_path: str | Path,
        progress: Callable[[str, float, int], None] | None = None, prompt: str = FROZEN_PROMPT) -> dict:
    """Review every contract into a run JSONL, resuming after the last finished contract.

    Each contract's finding lines and its timing line are written together and
    flushed, so a stopped run loses at most the contract in progress.
    """
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    calls_path = calls_path_for(out_path)
    calls_path.parent.mkdir(parents=True, exist_ok=True)
    done = _completed(out_path)
    new = 0
    with open(out_path, "a", encoding="utf-8") as out, open(calls_path, "a", encoding="utf-8") as log:
        for c in contracts:
            if c.id in done:
                continue
            findings, seconds, calls = review_contract(c, clauses, client, mode, prompt)
            for m in calls:
                log.write(json.dumps(m, ensure_ascii=False) + "\n")
            log.flush()
            lines = [json.dumps({**asdict(f), "type": "finding"}, ensure_ascii=False) for f in findings]
            lines.append(json.dumps({"contract_id": c.id, "seconds": round(seconds, 3), "type": "timing"}))
            out.write("\n".join(lines) + "\n")
            out.flush()
            os.fsync(out.fileno())
            done.add(c.id)
            new += 1
            if progress:
                progress(c.id, seconds, len(findings))
    return {"reviewed": new, "skipped": len(contracts) - new}


# The table for one contract

TABLE_QUOTE_WORDS = 40


def _short(quote: str, words: int = TABLE_QUOTE_WORDS) -> str:
    parts = quote.split()
    s = " ".join(parts[:words])
    if len(parts) > words:
        s += " ..."
    return s.replace("|", "\\|")


def render_table(contract: Contract, findings: list[Finding], clauses: list[dict]) -> str:
    """Markdown table: one row per clause type, verified quotes only."""
    mine = [f for f in findings if f.contract_id == contract.id]
    rows = [
        f"## {contract.id}",
        "",
        "| Clause type | Result | Quote | Offsets | Quote verified | Lawyer check |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for c in clauses:
        shown = sorted((f for f in mine if f.clause_type == c["name"] and f.verified and f.start is not None),
                       key=lambda f: f.start)
        if shown:
            quotes = "<br>".join(_short(f.quote) for f in shown)
            offsets = "<br>".join(f"{f.start}-{f.end}" for f in shown)
            marks = "<br>".join("yes" for _ in shown)
            rows.append(f"| {c['name']} | Found | {quotes} | {offsets} | {marks} |  |")
        else:
            rows.append(f"| {c['name']} | Not found |  |  |  |  |")
    dropped = sum(1 for f in mine if not f.verified)
    rows += ["", f"Unverified quotes dropped: {dropped}"]
    return "\n".join(rows) + "\n"
