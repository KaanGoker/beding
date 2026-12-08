"""Keyword baseline: what a reader does with Ctrl+F, one sentence at a time."""
from __future__ import annotations

import re

from beding.common import Contract, Finding

MAX_WORDS = 150

# A sentence ends at: . ! or ? (plus closing quotes or brackets) followed by whitespace and
# then a capital letter, digit, quote or opening bracket; or at a semicolon followed by a line
# break; or at a blank line. A dot after a known abbreviation does not end a sentence.
_END = re.compile(r"""(?:[.!?]["'”’)\]]*\s+(?=["'“(\[A-Z0-9])|;[ \t]*\n\s*|\n[ \t]*\n\s*)""")
_ABBREV = {"inc", "ltd", "co", "corp", "llc", "no", "nos", "sec", "art", "mr", "mrs", "ms", "dr",
           "st", "vs", "etc", "u.s", "e.g", "i.e", "approx", "fig", "para"}
_WORD = re.compile(r"\S+")


def split_sentences(text: str) -> list[tuple[int, int]]:
    """Sentence spans (start, end) in `text`, whitespace trimmed, empty ones skipped."""
    spans, pos = [], 0
    for m in _END.finditer(text):
        if text[m.start()] == ".":
            before = re.search(r"([A-Za-z.]+)$", text[max(0, m.start() - 12):m.start()])
            if before and before.group(1).lower().strip(".") in _ABBREV:
                continue
        _add(spans, text, pos, _cut(text, m))
        pos = m.end()
    _add(spans, text, pos, len(text))
    return spans


def _cut(text: str, m: re.Match) -> int:
    """End of the sentence text, before the trailing whitespace of the match."""
    return m.start() + len(m.group(0).rstrip())


def _add(spans: list, text: str, a: int, b: int) -> None:
    seg = text[a:b]
    lead = len(seg) - len(seg.lstrip())
    seg = seg.strip()
    if seg:
        spans.append((a + lead, a + lead + len(seg)))


def _pattern(keywords: list[str]) -> re.Pattern:
    parts = [r"\s+".join(re.escape(w) for w in k.split()) for k in keywords]
    return re.compile(r"(?<!\w)(?:" + "|".join(parts) + r")(?!\w)", re.IGNORECASE)


def _window(text: str, start: int, end: int, hit: int) -> tuple[int, int]:
    """If the sentence has more than MAX_WORDS words, MAX_WORDS words centered on the word at `hit`."""
    words = [(start + m.start(), start + m.end()) for m in _WORD.finditer(text[start:end])]
    if len(words) <= MAX_WORDS:
        return start, end
    idx = next(i for i, (a, b) in enumerate(words) if b > hit)
    first = min(max(0, idx - MAX_WORDS // 2), len(words) - MAX_WORDS)
    return words[first][0], words[first + MAX_WORDS - 1][1]


def keyword_review(contract: Contract, clauses: list[dict]) -> list[Finding]:
    """One verified Finding per sentence per clause type that contains a keyword."""
    text = contract.text
    sentences = split_sentences(text)
    findings = []
    for clause in clauses:
        pat = _pattern(clause["keywords"])
        for a, b in sentences:
            m = pat.search(text, a, b)
            if not m:
                continue
            s, e = _window(text, a, b, m.start())
            findings.append(Finding(contract.id, clause["name"], text[s:e], s, e, True))
    findings.sort(key=lambda f: (f.start, f.clause_type))
    return findings
