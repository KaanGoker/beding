"""Score a run against the CUAD labels.

Every published number comes from `score`. The rules:

- A case is one contract and one clause type. A labeled case has at least one span.
- A finding is shown only if it is verified (its quote was found word for word).
- A shown finding matches a label span of the same clause type in the same contract
  when their character overlap is at least half the length of the shorter of the two.
  A quote over 150 words (split on whitespace) never matches.
- A labeled case is found when any shown finding matches any of its spans.
"""
from __future__ import annotations

import json
import math
import statistics
from dataclasses import fields
from pathlib import Path

from beding.common import CLAUSE_TYPES, Finding, Span

MAX_QUOTE_WORDS = 150
Z_95 = 1.96

Labels = dict[str, dict[str, list[Span]]]

_FINDING_FIELDS = [f.name for f in fields(Finding)]


# Reading a run


def load_run(path: str | Path) -> tuple[list[Finding], dict[str, float]]:
    """Read a run JSONL: finding lines and timing lines.

    Returns the findings in file order and the seconds per contract
    (summed if a contract has more than one timing line).
    """
    findings: list[Finding] = []
    timings: dict[str, float] = {}
    with open(path, encoding="utf-8") as fh:
        for lineno, raw in enumerate(fh, start=1):
            line = raw.strip()
            if not line:
                continue
            obj = json.loads(line)
            kind = obj.get("type")
            if kind == "finding":
                findings.append(Finding(**{k: obj[k] for k in _FINDING_FIELDS}))
            elif kind == "timing":
                cid = obj["contract_id"]
                timings[cid] = timings.get(cid, 0.0) + float(obj["seconds"])
            else:
                raise ValueError(f"{path}:{lineno}: unknown line type {kind!r}")
    return findings, timings


# The match rule


def overlap(a_start: int, a_end: int, b_start: int, b_end: int) -> int:
    """Number of characters two half-open ranges share."""
    return max(0, min(a_end, b_end) - max(a_start, b_start))


def is_shown(f: Finding) -> bool:
    return f.verified and f.start is not None and f.end is not None


def span_matches(f: Finding, span: Span) -> bool:
    """True if a shown finding matches one label span (clause type checked by the caller)."""
    if not is_shown(f):
        return False
    if len(f.quote.split()) > MAX_QUOTE_WORDS:
        return False
    shared = overlap(f.start, f.end, span.start, span.end)
    shorter = min(f.end - f.start, span.end - span.start)
    return shared > 0 and 2 * shared >= shorter


def matched_spans(f: Finding, labels: Labels) -> list[Span]:
    """The label spans of the same contract and clause type that this finding matches."""
    spans = labels.get(f.contract_id, {}).get(f.clause_type, [])
    return [s for s in spans if span_matches(f, s)]


# Statistics


def wilson(k: int, n: int, z: float = Z_95) -> tuple[float, float] | None:
    """Wilson score interval for k successes out of n. None when n is 0."""
    if n == 0:
        return None
    p = k / n
    z2 = z * z
    denom = 1 + z2 / n
    center = (p + z2 / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z2 / (4 * n * n)) / denom
    return max(0.0, center - half), min(1.0, center + half)


def _pct(k: int, n: int) -> float | None:
    return 100.0 * k / n if n else None


def _found_block(found: int, n: int) -> dict:
    ci = wilson(found, n)
    return {
        "found": found,
        "labeled": n,
        "percent": _pct(found, n),
        "low": None if ci is None else 100.0 * ci[0],
        "high": None if ci is None else 100.0 * ci[1],
    }


# Scoring


def score(findings: list[Finding], timings: dict[str, float], labels: Labels) -> dict:
    """All numbers for one system.

    Only findings on contracts in `labels` are scored; findings on other contracts
    are counted in `outside_labels` so a mismatch between run and label set shows.
    """
    contracts = list(labels)
    in_scope = [f for f in findings if f.contract_id in labels]
    outside = len(findings) - len(in_scope)
    shown = [f for f in in_scope if is_shown(f)]

    # Which shown findings match, and which spans they touch.
    matching_flags: list[bool] = []
    touched: set[tuple[str, str, int]] = set()  # (contract, type, span index)
    for f in shown:
        spans = labels[f.contract_id].get(f.clause_type, [])
        hit = False
        for i, s in enumerate(spans):
            if span_matches(f, s):
                hit = True
                touched.add((f.contract_id, f.clause_type, i))
        matching_flags.append(hit)

    found_cases = {(cid, ct) for cid, ct, _ in touched}

    per_type: dict[str, dict] = {}
    for ct in CLAUSE_TYPES:
        labeled = [cid for cid in contracts if labels[cid].get(ct)]
        found = sum(1 for cid in labeled if (cid, ct) in found_cases)
        total_spans = sum(len(labels[cid].get(ct, [])) for cid in contracts)
        touched_ct = sum(1 for _, t, _ in touched if t == ct)
        shown_ct = [m for f, m in zip(shown, matching_flags) if f.clause_type == ct]
        per_type[ct] = {
            "cases": _found_block(found, len(labeled)),
            "shown": len(shown_ct),
            "matching": sum(shown_ct),
            "spans": {"touched": touched_ct, "total": total_spans, "percent": _pct(touched_ct, total_spans)},
        }

    labeled_n = sum(t["cases"]["labeled"] for t in per_type.values())
    found_n = sum(t["cases"]["found"] for t in per_type.values())
    span_total = sum(t["spans"]["total"] for t in per_type.values())
    span_touched = sum(t["spans"]["touched"] for t in per_type.values())
    matching_n = sum(matching_flags)

    per_contract = {cid: 0 for cid in contracts}
    for f in shown:
        per_contract[f.contract_id] += 1
    loads = list(per_contract.values())

    verified_n = sum(1 for f in in_scope if f.verified)

    speed = None
    if timings:
        secs = list(timings.values())
        speed = {
            "median_seconds": statistics.median(secs),
            "total_hours": sum(secs) / 3600.0,
            "contracts_timed": len(secs),
        }

    return {
        "contracts": len(contracts),
        "cases": _found_block(found_n, labeled_n),
        "quotes_match": {"matching": matching_n, "shown": len(shown), "percent": _pct(matching_n, len(shown))},
        "reading_load": {
            "mean": statistics.mean(loads) if loads else None,
            "median": statistics.median(loads) if loads else None,
        },
        "verified": {"verified": verified_n, "total": len(in_scope), "percent": _pct(verified_n, len(in_scope))},
        "speed": speed,
        "spans": {"touched": span_touched, "total": span_total, "percent": _pct(span_touched, span_total)},
        "per_type": per_type,
        "outside_labels": outside,
    }


def score_files(run_paths: dict[str, str], labels: Labels) -> dict[str, dict]:
    """Score several run files: {system name: run path} -> {system name: score dict}."""
    results = {}
    for system, path in run_paths.items():
        findings, timings = load_run(path)
        results[system] = score(findings, timings, labels)
    return results


# Markdown


def _p(x: float | None) -> str:
    return "n/a" if x is None else f"{x:.1f}%"


def _n(x: float | None) -> str:
    return "n/a" if x is None else f"{x:.1f}"


def _ci(block: dict) -> str:
    if block["low"] is None:
        return "n/a"
    return f"{block['low']:.1f} to {block['high']:.1f}"


def to_markdown(results: dict[str, dict]) -> str:
    """A main table with one row per system, then a per type table per system."""
    out = [
        "| System | Clauses found | Interval (95%) | Quotes that match | Quotes per contract (mean, median) | Quotes verified | Median seconds per contract |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for system, r in results.items():
        c, q, v, load = r["cases"], r["quotes_match"], r["verified"], r["reading_load"]
        speed = "n/a" if r["speed"] is None else f"{r['speed']['median_seconds']:.1f}"
        out.append(
            f"| {system} "
            f"| {c['found']} of {c['labeled']} ({_p(c['percent'])}) "
            f"| {_ci(c)} "
            f"| {q['matching']} of {q['shown']} ({_p(q['percent'])}) "
            f"| {_n(load['mean'])}, {_n(load['median'])} "
            f"| {v['verified']} of {v['total']} ({_p(v['percent'])}) "
            f"| {speed} |"
        )

    for system, r in results.items():
        out += [
            "",
            f"### {system}",
            "",
            f"Contracts: {r['contracts']}. Labeled spans found: {r['spans']['touched']} of {r['spans']['total']} ({_p(r['spans']['percent'])}).",
        ]
        if r["speed"] is not None:
            out.append(f"Total time: {r['speed']['total_hours']:.2f} hours over {r['speed']['contracts_timed']} contracts.")
        if r["outside_labels"]:
            out.append(f"Findings on contracts outside the label set, not scored: {r['outside_labels']}.")
        out += [
            "",
            "| Clause type | Labeled cases | Found | Interval (95%) | Quotes shown | Quotes that match | Labeled spans found |",
            "| --- | --- | --- | --- | --- | --- | --- |",
        ]
        for ct, t in r["per_type"].items():
            c, s = t["cases"], t["spans"]
            out.append(
                f"| {ct} | {c['labeled']} | {c['found']} ({_p(c['percent'])}) | {_ci(c)} "
                f"| {t['shown']} | {t['matching']} ({_p(_pct(t['matching'], t['shown']))}) "
                f"| {s['touched']} of {s['total']} ({_p(s['percent'])}) |"
            )
    return "\n".join(out) + "\n"
