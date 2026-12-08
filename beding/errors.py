"""Markdown for a human error review: missed labels and shown quotes that match no label.

Uses the match rule of `beding.score`. Layout runs and quote marks are changed for
reading only; nothing here feeds a number.
"""
from __future__ import annotations

import random
import re

from beding.common import CLAUSE_TYPES, Finding
from beding.score import Labels, is_shown, matched_spans

_LAYOUT = re.compile(r"[-_=*]{3,}")
_QUOTES = str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"'})


def trim(text: str, max_words: int) -> str:
    """Collapse layout runs and whitespace, cut to max_words words, mark a cut with '...'."""
    words = _LAYOUT.sub(" ", text.translate(_QUOTES)).split()
    if len(words) <= max_words:
        return " ".join(words)
    return " ".join(words[:max_words]) + " ..."


def _sample(items: list, n: int, seed: int) -> list:
    items = sorted(items)
    if len(items) <= n:
        return items
    return sorted(random.Random(seed).sample(items, n))


def error_sample(findings: list[Finding], labels: Labels, texts: dict[str, str],
                 n: int = 20, seed: int = 42) -> str:
    shown = [f for f in findings if f.contract_id in labels and is_shown(f)]

    misses = []
    for cid in labels:
        for ct in CLAUSE_TYPES:
            spans = labels[cid].get(ct, [])
            if not spans:
                continue
            if not any(matched_spans(f, labels) for f in shown
                       if f.contract_id == cid and f.clause_type == ct):
                misses.append((cid, ct))

    false_alarms = [(f.contract_id, f.clause_type, f.start, f.end, f.quote)
                    for f in shown if not matched_spans(f, labels)]

    miss_pick = _sample(misses, n, seed)
    fa_pick = _sample(false_alarms, n, seed)

    out = [
        "# Error review",
        "",
        f"Misses (labeled cases with no matching shown quote): {len(misses)} in total, {len(miss_pick)} sampled.",
        f"Shown quotes that match no label: {len(false_alarms)} in total, {len(fa_pick)} sampled.",
        "",
        "## Misses",
    ]
    for cid, ct in miss_pick:
        span = labels[cid][ct][0]
        label_text = trim(texts[cid][span.start:span.end], 120)
        same = [f for f in shown if f.contract_id == cid and f.clause_type == ct]
        out += ["", f"### {cid} | {ct}", "", f"Contract: {cid}", f"Clause type: {ct}",
                f'Labeled span: "{label_text}"']
        if same:
            out.append("Shown quotes of this type:")
            out += [f'- "{trim(f.quote, 60)}"' for f in same]
        else:
            out.append("Shown quotes of this type: no quote of this type")
        out += ["", "Pattern:"]

    out += ["", "## Shown quotes that match no label"]
    for cid, ct, _s, _e, quote in fa_pick:
        spans = labels[cid].get(ct, [])
        out += ["", f"### {cid} | {ct}", "", f"Contract: {cid}", f"Clause type: {ct}",
                f'Quote: "{trim(quote, 80)}"']
        if spans:
            span = spans[0]
            out += ["Contract has a label of this type: yes",
                    f'First labeled span: "{trim(texts[cid][span.start:span.end], 60)}"']
        else:
            out.append("Contract has a label of this type: no")
        out += ["", "Pattern:"]
    return "\n".join(out) + "\n"
