from beding import page
from beding.common import CLAUSE_TYPES, Contract, Finding, Span


def _score(found, labeled, shown, match, mean, secs):
    block = {"found": found, "labeled": labeled, "percent": 100.0 * found / labeled, "low": 10.0, "high": 90.0}
    per = {ct: {"cases": dict(block), "shown": shown, "matching": match} for ct in CLAUSE_TYPES}
    return {"contracts": 7, "cases": block,
            "quotes_match": {"matching": match, "shown": shown, "percent": 100.0 * match / shown},
            "reading_load": {"mean": mean, "median": mean}, "speed": {"median_seconds": secs},
            "per_type": per}


def test_page_numbers_and_no_long_dashes():
    text = "alpha beta gamma <b>delta</b> epsilon zeta " * 40
    c = Contract("T & Co", text)
    q = "<b>delta</b> epsilon"
    s0 = text.index(q)
    f = Finding("T & Co", "Exclusivity", q, s0, s0 + len(q), True)
    labels = {"Exclusivity": [Span(s0 + 3, s0 + 12)]}
    html = page.build_page(_score(9, 12, 40, 11, 5.5, 20.0), _score(6, 12, 80, 4, 12.5, 0.0),
                           "tag:1b", c, labels, [f])
    assert "found 9 of 12 labeled clauses; 11 of 40 quotes" in html
    assert "keyword search found 6 of 12, and 4 of 80" in html
    assert "75.0%" in html and "50.0%" in html and "95% interval 10.0 to 90.0" in html
    assert "Laptop model (tag:1b)" in html and "<mark>" in html and 'class="lab"' in html
    assert "&lt;b&gt;delta" in html and "<b>delta" not in html
    assert not any(ch in html for ch in "\u2014\u2013\u2212")
    assert "<script" not in html and "http://" not in html
