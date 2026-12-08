import json

import pytest

from beding.common import CLAUSE_TYPES, Finding, Span
from beding.score import load_run, score, score_files, span_matches, to_markdown, wilson

COC, ASSIGN = "Change of Control", "Anti-Assignment"


def shown(cid, ct, start, end, quote="some quoted words"):
    return Finding(cid, ct, quote, start, end, True)


def empty_labels(*cids):
    return {cid: {ct: [] for ct in CLAUSE_TYPES} for cid in cids}


# The match rule


def test_exactly_half_of_shorter_matches_one_less_does_not():
    span = Span(100, 120)  # 20 chars; the finding is shorter (10), so half is 5
    assert span_matches(shown("c", COC, 115, 125), span)  # overlap 115..120 = 5
    assert not span_matches(shown("c", COC, 116, 126), span)  # overlap 4


def test_half_rule_uses_shorter_side_when_span_is_shorter():
    span = Span(0, 10)  # 10 chars, the finding is 100
    assert span_matches(shown("c", COC, 5, 105), span)  # overlap 5
    assert not span_matches(shown("c", COC, 6, 106), span)  # overlap 4


def test_touching_ranges_do_not_match():
    assert not span_matches(shown("c", COC, 10, 20), Span(20, 30))


def test_type_mismatch_never_matches():
    labels = empty_labels("c")
    labels["c"][COC] = [Span(0, 50)]
    r = score([shown("c", ASSIGN, 0, 50)], {}, labels)
    assert r["cases"]["found"] == 0
    assert r["quotes_match"]["matching"] == 0
    assert r["quotes_match"]["shown"] == 1


def test_quote_over_150_words_never_matches():
    long_quote = " ".join(["w"] * 151)
    ok_quote = " ".join(["w"] * 150)
    span = Span(0, 1000)
    assert not span_matches(shown("c", COC, 0, 1000, long_quote), span)
    assert span_matches(shown("c", COC, 0, 1000, ok_quote), span)


def test_unverified_excluded():
    labels = empty_labels("c")
    labels["c"][COC] = [Span(0, 50)]
    bad = Finding("c", COC, "q", 0, 50, False)  # offsets present but not verified
    none = Finding("c", COC, "q", None, None, False)
    r = score([bad, none], {}, labels)
    assert r["cases"]["found"] == 0
    assert r["quotes_match"]["shown"] == 0
    assert r["reading_load"]["mean"] == 0
    assert r["verified"] == {"verified": 0, "total": 2, "percent": 0.0}


# Cases, quotes, reading load


def test_case_with_two_spans_found_by_one_finding():
    labels = empty_labels("c")
    labels["c"][COC] = [Span(0, 40), Span(50, 90)]
    r = score([shown("c", COC, 10, 80)], {}, labels)  # covers 30 of span 1, 30 of span 2
    assert r["cases"]["labeled"] == 1
    assert r["cases"]["found"] == 1
    assert r["quotes_match"] == {"matching": 1, "shown": 1, "percent": 100.0}
    assert r["spans"]["touched"] == 2 and r["spans"]["total"] == 2
    t = r["per_type"][COC]
    assert t["cases"]["found"] == 1 and t["shown"] == 1 and t["matching"] == 1


def test_span_recall_counts_untouched_span():
    labels = empty_labels("c")
    labels["c"][COC] = [Span(0, 40), Span(500, 540)]
    r = score([shown("c", COC, 0, 40)], {}, labels)
    assert r["cases"]["found"] == 1
    assert r["spans"] == {"touched": 1, "total": 2, "percent": 50.0}


def test_findings_on_unlabeled_contracts_lower_quotes_that_match():
    labels = empty_labels("a", "b")
    labels["a"][COC] = [Span(0, 40)]
    findings = [
        shown("a", COC, 0, 40),  # matches
        shown("b", COC, 0, 40),  # contract b has no label at all
        shown("a", ASSIGN, 0, 40),  # contract a has no label of this type
    ]
    r = score(findings, {}, labels)
    assert r["cases"] == {**r["cases"], "found": 1, "labeled": 1}
    assert r["quotes_match"]["matching"] == 1
    assert r["quotes_match"]["shown"] == 3
    assert r["quotes_match"]["percent"] == pytest.approx(100 / 3)


def test_findings_outside_label_set_are_reported_not_scored():
    labels = empty_labels("a")
    r = score([shown("zzz", COC, 0, 10)], {}, labels)
    assert r["outside_labels"] == 1
    assert r["quotes_match"]["shown"] == 0


def test_reading_load_counts_zero_finding_contracts():
    labels = empty_labels("a", "b", "c", "d")
    findings = [shown("a", COC, 0, 10), shown("a", COC, 20, 30), shown("a", ASSIGN, 0, 10), shown("b", COC, 0, 10)]
    r = score(findings, {}, labels)
    # loads per contract: 3, 1, 0, 0
    assert r["reading_load"]["mean"] == 1.0
    assert r["reading_load"]["median"] == 0.5


def test_duplicate_quotes_are_counted_as_they_are_in_the_run():
    labels = empty_labels("a")
    labels["a"][COC] = [Span(0, 40)]
    r = score([shown("a", COC, 0, 40), shown("a", COC, 0, 40)], {}, labels)
    assert r["quotes_match"] == {"matching": 2, "shown": 2, "percent": 100.0}
    assert r["cases"]["found"] == 1


# Speed


def test_speed_from_timings():
    labels = empty_labels("a", "b", "c")
    r = score([], {"a": 10.0, "b": 30.0, "c": 3560.0}, labels)
    assert r["speed"]["median_seconds"] == 30.0
    assert r["speed"]["total_hours"] == pytest.approx(1.0)
    assert score([], {}, labels)["speed"] is None


# Wilson


def test_wilson_8_of_10():
    # By hand: p = 0.8, z^2 = 3.8416, z^2/n = 0.38416, denom = 1.38416.
    # center = (0.8 + 0.19208) / 1.38416 = 0.716731
    # half = 1.96 * sqrt(0.016 + 0.009604) / 1.38416 = 1.96 * 0.160012 / 1.38416 = 0.226580
    # interval = 0.490151 to 0.943311
    low, high = wilson(8, 10)
    assert low == pytest.approx(0.490151, abs=1e-5)
    assert high == pytest.approx(0.943311, abs=1e-5)


def test_wilson_edges():
    # 0 of 10: center = 0.19208 / 1.38416 = 0.138771, half = 1.96 * sqrt(0.009604) / 1.38416 = 0.138771
    low, high = wilson(0, 10)
    assert low == 0.0
    assert high == pytest.approx(0.277542, abs=1e-5)
    low, high = wilson(10, 10)
    assert low == pytest.approx(1 - 0.277542, abs=1e-5)
    assert high == 1.0
    assert wilson(0, 0) is None


def test_score_carries_wilson_in_percent():
    labels = empty_labels(*[f"c{i}" for i in range(10)])
    for i in range(10):
        labels[f"c{i}"][COC] = [Span(0, 10)]
    findings = [shown(f"c{i}", COC, 0, 10) for i in range(8)]
    c = score(findings, {}, labels)["cases"]
    assert (c["found"], c["labeled"], c["percent"]) == (8, 10, 80.0)
    assert c["low"] == pytest.approx(49.0151, abs=1e-3)
    assert c["high"] == pytest.approx(94.3311, abs=1e-3)


# Empty run, files, markdown


def test_empty_run():
    labels = empty_labels("a", "b")
    labels["a"][COC] = [Span(0, 10)]
    r = score([], {}, labels)
    assert r["cases"]["found"] == 0 and r["cases"]["labeled"] == 1
    assert r["quotes_match"] == {"matching": 0, "shown": 0, "percent": None}
    assert r["verified"]["percent"] is None
    assert r["reading_load"] == {"mean": 0, "median": 0}
    assert r["speed"] is None
    assert "n/a" in to_markdown({"empty": r})


def test_load_run_and_score_files(tmp_path):
    path = tmp_path / "model-dev.jsonl"
    lines = [
        {"type": "finding", "contract_id": "a", "clause_type": COC, "quote": "q", "start": 0, "end": 10, "verified": True},
        {"type": "finding", "contract_id": "a", "clause_type": COC, "quote": "x", "start": None, "end": None, "verified": False},
        {"type": "timing", "contract_id": "a", "seconds": 12.5},
    ]
    path.write_text("\n".join(json.dumps(x) for x in lines) + "\n\n", encoding="utf-8")
    findings, timings = load_run(path)
    assert findings[0] == Finding("a", COC, "q", 0, 10, True)
    assert findings[1].verified is False and findings[1].start is None
    assert timings == {"a": 12.5}

    labels = empty_labels("a")
    labels["a"][COC] = [Span(0, 10)]
    results = score_files({"model": str(path)}, labels)
    assert results["model"]["cases"]["found"] == 1
    assert results["model"]["verified"]["verified"] == 1


def test_load_run_rejects_unknown_line(tmp_path):
    path = tmp_path / "bad.jsonl"
    path.write_text(json.dumps({"contract_id": "a"}) + "\n", encoding="utf-8")
    with pytest.raises(ValueError):
        load_run(path)


def test_markdown_renders():
    labels = empty_labels("a", "b")
    labels["a"][COC] = [Span(0, 10)]
    labels["b"][COC] = [Span(0, 10)]
    results = {
        "keyword": score([shown("a", COC, 0, 10), shown("a", ASSIGN, 0, 10)], {}, labels),
        "model": score([shown("a", COC, 0, 10), shown("b", COC, 0, 10)], {"a": 4.0, "b": 6.0}, labels),
    }
    md = to_markdown(results)
    assert "| keyword | 1 of 2 (50.0%)" in md
    assert "| model | 2 of 2 (100.0%)" in md
    assert "1 of 2 (50.0%)" in md  # keyword quotes that match
    assert "### model" in md and "| Change of Control |" in md
    assert "| 5.0 |" in md  # model median seconds
    for code in (0x2014, 0x2013, 0x2212):  # em dash, en dash, minus sign
        assert chr(code) not in md
