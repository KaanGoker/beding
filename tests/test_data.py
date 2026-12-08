import json

import pytest

from beding.common import CLAUSE_TYPES, Span
from beding.data import STATS, fix_span, load_clauses, load_split, make_dev_list


def _entry(title, text, answers):
    qas = []
    for cuad, lst in answers.items():
        qas.append({"id": f"{title}__{cuad}", "answers": [{"text": t, "answer_start": s} for t, s in lst]})
    qas.append({"id": f"{title}__Parties", "answers": [{"text": "X", "answer_start": 0}]})
    return {"title": title, "paragraphs": [{"context": text, "qas": qas}]}


@pytest.fixture
def data_dir(tmp_path):
    a = _entry("A", "Intro. Neither party may assign. Done.", {"Anti-Assignment": [("Neither party may assign.", 7)]})
    # wrong offset (5 instead of 7): must be fixed by searching
    b = _entry("B", "Intro. Exclusive rights granted. End.", {"Exclusivity": [("Exclusive rights granted.", 3)]})
    c = _entry("C", "Nothing here.", {})
    (tmp_path / "CUADv1.json").write_text(json.dumps({"data": [a, b, c]}))
    (tmp_path / "test.json").write_text(json.dumps({"data": [c]}))
    return tmp_path


def test_offsets_checked_and_fixed(data_dir):
    contracts, labels = load_split("train", str(data_dir))
    assert [c.id for c in contracts] == ["A", "B"]
    assert STATS["labels"] == 2 and STATS["mismatch"] == 1 and STATS["fixed"] == 1 and STATS["dropped"] == 0
    for c in contracts:
        assert set(labels[c.id]) == set(CLAUSE_TYPES)
        for spans in labels[c.id].values():
            for s in spans:
                assert c.text[s.start:s.end]
    b = contracts[1].text
    s = labels["B"]["Exclusivity"][0]
    assert b[s.start:s.end] == "Exclusive rights granted."
    assert labels["A"]["Exclusivity"] == []


def test_test_split_and_dev_order(data_dir):
    contracts, labels = load_split("test", str(data_dir))
    assert [c.id for c in contracts] == ["C"]
    dev = data_dir / "dev.txt"
    dev.write_text("B\nA\n")
    contracts, _ = load_split("dev", str(data_dir), dev_file=dev)
    assert [c.id for c in contracts] == ["B", "A"]


def test_fix_span_unfindable():
    assert fix_span("abc", "zzz", 0) is None
    assert fix_span("ab ab", "ab", 3) == Span(3, 5)
    assert fix_span("ab ab", "ab", 2) == Span(3, 5)


def test_dev_list_constraint():
    labels, titles = {}, []
    for i in range(60):
        t = f"t{i}"
        titles.append(t)
        labels[t] = {c: ([Span(0, 1)] if (i + j) % 3 == 0 else []) for j, c in enumerate(CLAUSE_TYPES)}
    dev = make_dev_list(labels, titles, n=30, seed=42, min_per_type=8)
    assert len(dev) == len(set(dev)) == 30
    for c in CLAUSE_TYPES:
        assert sum(bool(labels[t][c]) for t in dev) >= 8
    assert dev == make_dev_list(labels, titles, n=30, seed=42, min_per_type=8)


def test_load_clauses():
    cl = load_clauses("clauses.yaml")
    assert [c["name"] for c in cl] == CLAUSE_TYPES
    assert all(c["keywords"] and c["description"] and c["cuad_name"] for c in cl)
