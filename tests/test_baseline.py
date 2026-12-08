from beding.baseline import keyword_review, split_sentences
from beding.common import Contract

CLAUSES = [
    {"name": "Anti-Assignment", "keywords": ["assign", "assignment"]},
    {"name": "Exclusivity", "keywords": ["exclusive"]},
]


def test_sentence_offsets():
    text = "First one. Second; \nthird part\n\nFourth, Inc. stays whole. Last"
    spans = split_sentences(text)
    quotes = [text[a:b] for a, b in spans]
    assert quotes == ["First one.", "Second;", "third part", "Fourth, Inc. stays whole.", "Last"]


def test_finding_offsets_match_quote():
    text = "Intro text here. Neither party may assign this Agreement. The fee is 5 dollars."
    c = Contract("c1", text)
    f = keyword_review(c, CLAUSES)
    assert len(f) == 1
    assert f[0].clause_type == "Anti-Assignment" and f[0].verified
    assert text[f[0].start:f[0].end] == f[0].quote == "Neither party may assign this Agreement."


def test_word_boundary_no_partial_hit():
    # "assignments" does not match the keyword "assign" or "assignment": keywords are whole words
    c = Contract("c2", "These assignments are listed below. Nothing else.")
    assert keyword_review(c, CLAUSES) == []
    c = Contract("c3", "The ASSIGNMENT is void.")
    assert len(keyword_review(c, CLAUSES)) == 1  # case-insensitive


def test_one_finding_per_sentence_per_type_and_two_types():
    text = "The licence is exclusive; it may not be assigned or assign again, assignment too."
    f = keyword_review(Contract("c4", text), CLAUSES)
    assert sorted(x.clause_type for x in f) == ["Anti-Assignment", "Exclusivity"]


def test_long_sentence_window_150_words():
    words = [f"w{i}" for i in range(400)]
    words[300] = "exclusive"
    text = "Start. " + " ".join(words) + ". End."
    f = keyword_review(Contract("c5", text), CLAUSES)
    assert len(f) == 1
    q = f[0].quote
    assert len(q.split()) == 150
    assert "exclusive" in q
    assert text[f[0].start:f[0].end] == q
    assert q.split().index("exclusive") in range(70, 80)


def test_window_clipped_at_sentence_start():
    words = ["exclusive"] + [f"w{i}" for i in range(300)]
    text = " ".join(words) + "."
    f = keyword_review(Contract("c6", text), CLAUSES)
    assert len(f[0].quote.split()) == 150 and f[0].quote.startswith("exclusive")
