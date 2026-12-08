"""The one results page: docs/index.html, static, self-contained, no scripts.

Every number comes from score.score_files (the score dicts); nothing is typed in here.
"""
from __future__ import annotations

import html
import re
from pathlib import Path

from beding import data, score
from beding.common import CLAUSE_TYPES, Contract, Finding, Span

WINDOW_WORDS = 80
QUOTE_WORDS_IN_TABLE = 45
QUOTES_IN_TABLE = 3
REPO = "https://github.com/KaanGoker/beding"
CUAD = "https://www.atticusprojectai.org/cuad"
SITE = "https://kaangoker.dev"

TITLE = "Beding"
SUBTITLE = ("How well an open model on a laptop finds deal clauses in contracts, "
            "on the machine itself, measured against lawyer-supervised labels.")

LIMITS = [
    "US contracts in English from SEC filings (CUAD); other countries, languages and contract kinds are not measured.",
    "The model may have seen CUAD in training (it has been public since 2021).",
    "CUAD labels are not complete: a quote that does not match a label can still be a real clause.",
    "One model, one quantisation, one prompt, on one 8 GB laptop GPU.",
    "A first pass for a lawyer to check, not legal advice.",
]

CSS = """
:root{--bg:#f7f5ef;--fg:#1d2530;--muted:#5f6b7a;--card:#fff;--line:#e2ddd2;--accent:#173b5c;--soft:#eef2f7;--mark:#ffe9a8;--label:#2e7d4f;--ok:#2e7d4f}
@media (prefers-color-scheme:dark){:root{--bg:#12171e;--fg:#e8e6e0;--muted:#9aa5b4;--card:#1b222c;--line:#2c3541;--accent:#8fb8de;--soft:#222b36;--mark:#5a4a1a;--label:#6fcf97;--ok:#6fcf97}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.5 Georgia,"Times New Roman",serif}
a{color:var(--accent)}
.wrap{max-width:980px;margin:0 auto;padding:0 16px}
h1{font-size:1.9rem;line-height:1.15;margin:26px 0 6px}
h2{font-size:1.15rem;margin:26px 0 8px}
h3{font-size:1rem;margin:16px 0 6px}
.lead{font-size:1.05rem;color:var(--muted);margin:0 0 14px;max-width:720px}
.headline{font-size:1.15rem;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 16px;margin:12px 0}
.muted{color:var(--muted)}
.small{font-size:.88rem}
.scroll{overflow-x:auto;-webkit-overflow-scrolling:touch}
table{border-collapse:collapse;width:100%;font-size:.92rem;background:var(--card)}
th,td{text-align:left;padding:6px 8px;border-bottom:1px solid var(--line);vertical-align:top}
th{font-family:system-ui,sans-serif;font-size:.78rem;color:var(--muted)}
td.num{font-variant-numeric:tabular-nums}
.sub{display:block;color:var(--muted);font-size:.8rem}
details{border:1px solid var(--line);border-radius:10px;background:var(--card);padding:8px 14px;margin:12px 0}
summary{cursor:pointer;font-family:system-ui,sans-serif;font-size:.92rem}
.found{color:var(--ok);font-weight:700}
.nf{color:var(--muted)}
.legend{font-family:system-ui,sans-serif;font-size:.85rem;margin:8px 0}
mark{background:var(--mark);color:inherit;padding:0 1px;border-radius:2px}
.lab{text-decoration:underline;text-decoration-color:var(--label);text-decoration-thickness:2px;text-underline-offset:3px}
.passage{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 14px;margin:8px 0;font-size:.93rem;overflow-wrap:anywhere}
.passage .tag{font-family:system-ui,sans-serif;font-size:.72rem;color:var(--muted);display:block;margin-bottom:4px}
ul.limits{padding-left:20px;margin:0}
.foot{border-top:1px solid var(--line);margin-top:34px;padding:14px 0 28px;font-size:.88rem;color:var(--muted)}
table.wide{min-width:560px}
th[scope=row]{white-space:nowrap}
@media (max-width:600px){h1{font-size:1.5rem}.headline{font-size:1.02rem}}
"""


def esc(s: str) -> str:
    return html.escape(s, quote=True)


# Number formatting. All values come from the score dicts.


def pct(x: float | None) -> str:
    return "n/a" if x is None else f"{x:.1f}%"


def num1(x: float | None) -> str:
    return "n/a" if x is None else f"{x:.1f}"


def interval(block: dict) -> str:
    if block.get("low") is None:
        return "n/a"
    return f"{block['low']:.1f} to {block['high']:.1f}"


def headline(model: dict, keyword: dict) -> str:
    mc, kc = model["cases"], keyword["cases"]
    mq, kq = model["quotes_match"], keyword["quotes_match"]
    return (
        f"On {model['contracts']} public contracts labeled under lawyers' supervision, "
        f"an open model on an 8 GB laptop GPU, with no data leaving the machine, found {mc['found']} of {mc['labeled']} labeled clauses; "
        f"{mq['matching']} of {mq['shown']} quotes it showed match a label. "
        f"A keyword search found {kc['found']} of {kc['labeled']}, "
        f"and {kq['matching']} of {kq['shown']} of what it flagged match."
    )


def _system_row(name: str, sc: dict) -> str:
    c, q, rl, sp = sc["cases"], sc["quotes_match"], sc["reading_load"], sc["speed"]
    secs = num1(sp["median_seconds"]) if sp else "n/a"
    return (
        f"<tr><th scope=\"row\">{esc(name)}</th>"
        f"<td class=\"num\">{c['found']} of {c['labeled']}, {pct(c['percent'])}"
        f"<span class=\"sub\">95% interval {interval(c)}</span></td>"
        f"<td class=\"num\">{q['matching']} of {q['shown']}, {pct(q['percent'])}</td>"
        f"<td class=\"num\">{num1(rl['mean'])}</td>"
        f"<td class=\"num\">{secs}</td>"
        f"<td>No</td></tr>"
    )


def main_table(model: dict, keyword: dict, model_tag: str) -> str:
    return (
        "<div class=\"scroll\"><table class=\"wide\">"
        "<thead><tr><th></th><th>Clauses found</th><th>Quotes that match</th>"
        "<th>Quotes to read per contract (mean)</th><th>Seconds per contract (median)</th>"
        "<th>Data leaves the machine</th></tr></thead><tbody>"
        + _system_row("Keyword search", keyword)
        + _system_row(f"Laptop model ({model_tag})", model)
        + "</tbody></table></div>"
    )


def per_type_table(model: dict) -> str:
    rows = []
    for ct in CLAUSE_TYPES:
        t = model["per_type"][ct]
        c = t["cases"]
        rows.append(
            f"<tr><th scope=\"row\">{esc(ct)}</th><td class=\"num\">{c['labeled']}</td>"
            f"<td class=\"num\">{c['found']} ({pct(c['percent'])})</td>"
            f"<td class=\"num\">{t['matching']} of {t['shown']}</td></tr>"
        )
    return (
        "<details><summary>Per clause type (laptop model)</summary><div class=\"scroll\"><table>"
        "<thead><tr><th>Clause type</th><th>Labeled (n)</th><th>Found</th><th>Quotes that match</th></tr></thead><tbody>"
        + "".join(rows) + "</tbody></table></div></details>"
    )


# Example contract


def shown_findings(findings: list[Finding], contract_id: str) -> list[Finding]:
    return sorted((f for f in findings if f.contract_id == contract_id and score.is_shown(f)),
                  key=lambda f: (f.start, f.end))


def short_quote(q: str) -> str:
    words = q.split()
    if len(words) <= QUOTE_WORDS_IN_TABLE:
        return " ".join(words)
    return " ".join(words[:QUOTE_WORDS_IN_TABLE]) + " ..."


def example_table(contract: Contract, findings: list[Finding]) -> str:
    mine = shown_findings(findings, contract.id)
    rows = []
    for ct in CLAUSE_TYPES:
        qs = [f for f in mine if f.clause_type == ct]
        if qs:
            cell = "".join(f"<p style=\"margin:0 0 6px\">{esc(short_quote(f.quote))}</p>" for f in qs[:QUOTES_IN_TABLE])
            if len(qs) > QUOTES_IN_TABLE:
                cell += f"<p class=\"muted small\" style=\"margin:0\">and {len(qs) - QUOTES_IN_TABLE} more, highlighted below</p>"
            rows.append(f"<tr><th scope=\"row\">{esc(ct)}</th><td class=\"found\">Found</td><td>{cell}</td><td></td></tr>")
        else:
            rows.append(f"<tr><th scope=\"row\">{esc(ct)}</th><td class=\"nf\">Not found</td><td></td><td></td></tr>")
    return (
        "<div class=\"scroll\"><table class=\"wide\"><thead><tr><th>Clause type</th><th>Result</th>"
        "<th>Verified quotes</th><th>Lawyer check</th></tr></thead><tbody>"
        + "".join(rows) + "</tbody></table></div>"
    )


def _word_bounds(text: str) -> list[tuple[int, int]]:
    return [(m.start(), m.end()) for m in re.finditer(r"\S+", text)]


def windows(text: str, intervals: list[tuple[int, int]], words: int = WINDOW_WORDS) -> list[tuple[int, int]]:
    """Merged character windows: each interval widened by `words` words on both sides."""
    if not intervals:
        return []
    wb = _word_bounds(text)
    starts = [s for s, _ in wb]
    import bisect
    out: list[list[int]] = []
    for s, e in sorted(intervals):
        i = max(0, bisect.bisect_right(starts, s) - 1 - words)
        j = min(len(wb) - 1, bisect.bisect_left(starts, e) + words)
        lo, hi = wb[i][0], wb[j][1]
        lo, hi = min(lo, s), max(hi, e)
        if out and lo <= out[-1][1]:
            out[-1][1] = max(out[-1][1], hi)
        else:
            out.append([lo, hi])
    return [(a, b) for a, b in out]


def render_window(text: str, lo: int, hi: int, marks: list[tuple[int, int]], labs: list[tuple[int, int]]) -> str:
    cuts = {lo, hi}
    for s, e in marks + labs:
        for p in (s, e):
            if lo <= p <= hi:
                cuts.add(p)
    pts = sorted(cuts)
    parts = []
    for a, b in zip(pts, pts[1:]):
        seg = esc(text[a:b])
        in_mark = any(s <= a and b <= e for s, e in marks)
        in_lab = any(s <= a and b <= e for s, e in labs)
        if in_lab:
            seg = f"<span class=\"lab\">{seg}</span>"
        if in_mark:
            seg = f"<mark>{seg}</mark>"
        parts.append(seg)
    return "".join(parts)


def example_passages(contract: Contract, findings: list[Finding], labels_of: dict[str, list[Span]]) -> str:
    text = contract.text
    marks = [(f.start, f.end) for f in shown_findings(findings, contract.id)]
    labs = [(s.start, s.end) for spans in labels_of.values() for s in spans]
    wins = windows(text, marks + labs)
    if not wins:
        return "<p class=\"muted\">Neither a quote nor a label in this contract.</p>"
    out = []
    for k, (lo, hi) in enumerate(wins, 1):
        pre = "... " if lo > 0 else ""
        post = " ..." if hi < len(text) else ""
        out.append(
            f"<div class=\"passage\"><span class=\"tag\">Passage {k} of {len(wins)}</span>"
            f"{pre}{render_window(text, lo, hi, marks, labs)}{post}</div>"
        )
    return "".join(out)


def pick_example(contracts: list[Contract], labels: dict, title: str | None) -> Contract:
    by_id = {c.id: c for c in contracts}
    if title:
        if title not in by_id:
            raise ValueError(f"example contract {title!r} is not in the split")
        return by_id[title]
    return contracts[0]


def build_page(model_score: dict, keyword_score: dict, model_tag: str, example: Contract,
               example_labels: dict[str, list[Span]], model_findings: list[Finding]) -> str:
    head = headline(model_score, keyword_score)
    legend = ("<p class=\"legend\"><mark>Highlighted</mark>: a quote the model showed, checked word for word in the contract. "
              "<span class=\"lab\">Underlined</span>: a span the CUAD labels mark as that clause.</p>")
    limits = "".join(f"<li>{esc(x)}</li>" for x in LIMITS)
    return (
        "<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
        f"<title>{TITLE}</title><meta name=\"description\" content=\"{esc(SUBTITLE)}\">"
        f"<style>{CSS}</style></head><body><main class=\"wrap\">"
        f"<h1>{TITLE}</h1><p class=\"lead\">{esc(SUBTITLE)}</p>"
        f"<p class=\"headline\">{esc(head)}</p>"
        + main_table(model_score, keyword_score, model_tag)
        + per_type_table(model_score)
        + f"<h2>One example contract</h2><p class=\"muted small\">{esc(example.id)}</p>"
        + example_table(example, model_findings)
        + "<details class=\"passages\"><summary>The passages in the contract text</summary>" + legend
        + example_passages(example, model_findings, example_labels) + "</details>"
        + f"<h2>Limits</h2><ul class=\"limits\">{limits}</ul>"
        f"<footer class=\"foot\"><p><a href=\"{REPO}\" rel=\"noopener\">Code and data on GitHub</a>. "
        f"Data: <a href=\"{CUAD}\" rel=\"noopener\">CUAD v1</a> by The Atticus Project, CC BY 4.0. "
        f"Built by <a href=\"{SITE}\" rel=\"noopener\">Kaan Goker</a>.</p></footer>"
        "</main></body></html>\n"
    )


def make_page(split: str, model_run: str, keyword_run: str, example: str | None = None,
              model_tag: str | None = None, data_dir: str = "data") -> str:
    from beding import review
    contracts, labels = data.load_split(split, data_dir)
    scores = score.score_files({"model": model_run, "keyword": keyword_run}, labels)
    ex = pick_example(contracts, labels, example)
    findings, _ = score.load_run(model_run)
    return build_page(scores["model"], scores["keyword"], model_tag or review.FROZEN_MODEL, ex,
                      labels[ex.id], findings)


def write_page(out: str | Path, **kw) -> Path:
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(make_page(**kw), encoding="utf-8")
    return out
