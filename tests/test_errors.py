from beding.common import Finding, Span
from beding.errors import error_sample, trim


def _f(cid, ct, text, quote, verified=True):
    i = text.find(quote)
    return Finding(cid, ct, quote, i if verified else None, i + len(quote) if verified else None, verified)


TEXT = "Intro. Either party may not assign this agreement. Filler. Supplier shall not compete with buyer. End."
A = "Either party may not assign this agreement."
B = "Supplier shall not compete with buyer."


def _labels():
    return {"c1": {"Anti-Assignment": [Span(TEXT.find(A), TEXT.find(A) + len(A))],
                   "Non-Compete": [Span(TEXT.find(B), TEXT.find(B) + len(B))]}}


def test_miss_and_false_alarm_appear():
    findings = [_f("c1", "Anti-Assignment", TEXT, A),          # hit
                _f("c1", "Non-Compete", TEXT, "Filler."),       # false alarm, labeled type
                _f("c1", "Exclusivity", TEXT, "Intro.")]        # false alarm, no label
    md = error_sample(findings, _labels(), {"c1": TEXT})
    assert "Misses (labeled cases with no matching shown quote): 1 in total, 1 sampled." in md
    assert "Shown quotes that match no label: 2 in total, 2 sampled." in md
    assert "### c1 | Non-Compete" in md
    assert 'Labeled span: "Supplier shall not compete with buyer."' in md
    assert 'Shown quotes of this type:\n- "Filler."' in md
    assert "Contract has a label of this type: no" in md
    assert 'First labeled span: "Supplier shall not compete with buyer."' in md
    assert md.count("Pattern:") == 3


def test_no_quote_of_type_and_unverified_ignored():
    findings = [_f("c1", "Anti-Assignment", TEXT, A, verified=False)]
    md = error_sample(findings, _labels(), {"c1": TEXT})
    assert "Misses (labeled cases with no matching shown quote): 2 in total" in md
    assert "no quote of this type" in md
    assert "Shown quotes that match no label: 0 in total" in md


def test_sampling_deterministic_and_capped():
    labels, texts = {}, {}
    for i in range(30):
        cid = f"c{i:02d}"
        texts[cid] = TEXT
        labels[cid] = {"Anti-Assignment": [Span(0, 5)]}
    a = error_sample([], labels, texts, n=5, seed=1)
    assert a == error_sample([], labels, texts, n=5, seed=1)
    assert a != error_sample([], labels, texts, n=5, seed=2)
    assert "30 in total, 5 sampled" in a
    assert a.count("Pattern:") == 5
    ids = [l for l in a.splitlines() if l.startswith("### ")]
    assert ids == sorted(ids)


def test_trim():
    assert trim(" ".join(["w"] * 10), 5) == "w w w w w ..."
    assert trim("a ------ b ____ c =====", 10) == "a b c"
    assert trim("“x” it’s", 10) == "\"x\" it's"
