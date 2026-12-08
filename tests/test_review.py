import json
import re

import pytest

from beding import review
from beding.common import CLAUSE_TYPES, Contract, Finding
from beding.review import (
    OllamaClient,
    PromptTooLong,
    chunk,
    find_quote,
    normalise,
    render_table,
    review_contract,
    run,
)

CLAUSES = [{"name": n, "description": f"Definition of {n}."} for n in CLAUSE_TYPES]
LDQ, RDQ, RSQ = "\u201c", "\u201d", "\u2019"


def words_text(n, para_every=None, line_every=None):
    out = []
    for i in range(n):
        out.append(f"w{i}")
        if para_every and (i + 1) % para_every == 0:
            out.append("\n\n")
        elif line_every and (i + 1) % line_every == 0:
            out.append("\n")
        else:
            out.append(" ")
    return "".join(out)


def words_in(text, rng):
    return re.findall(r"\S+", text[rng[0]:rng[1]])


# chunk


def test_chunk_short_text_is_one_range():
    assert chunk("a b c", words=10, overlap=2) == [(0, 5)]
    assert chunk("", words=10, overlap=2) == [(0, 0)]


def test_chunk_covers_text_with_overlap_and_is_deterministic():
    text = "  " + words_text(1000) + "  \n"
    ranges = chunk(text, words=100, overlap=20)
    assert ranges == chunk(text, words=100, overlap=20)
    assert ranges[0][0] == 0 and ranges[-1][1] == len(text)
    for (s1, e1), (s2, e2) in zip(ranges, ranges[1:]):
        assert s2 < e1  # overlap, no gap
        shared = len(re.findall(r"\S+", text[s2:e1]))
        assert shared == 20
    for r in ranges[:-1]:
        assert len(words_in(text, r)) == 100
    all_words = set(re.findall(r"\S+", text))
    seen = set()
    for r in ranges:
        seen |= set(words_in(text, r))
    assert seen == all_words


def test_chunk_prefers_paragraph_break_then_line_break():
    text = words_text(300, para_every=95)
    ranges = chunk(text, words=100, overlap=20)
    assert words_in(text, ranges[0])[-1] == "w94"
    assert text[ranges[0][1]:ranges[0][1] + 2] == "\n\n"

    text = words_text(300, line_every=97)
    ranges = chunk(text, words=100, overlap=20)
    assert words_in(text, ranges[0])[-1] == "w96"

    # a break far from the limit is not used
    text = words_text(300, para_every=50)
    ranges = chunk(text, words=100, overlap=20)
    assert words_in(text, ranges[0])[-1] == "w99"


def test_chunk_rejects_overlap_not_below_words():
    with pytest.raises(ValueError):
        chunk("a b", words=5, overlap=5)


# find_quote


def assert_exact(text, quote, got):
    assert got is not None
    s, e = got
    got_norm = normalise(text[s:e])[0]
    marks = '"' + LDQ + RDQ
    assert got_norm in (normalise(quote.strip())[0], normalise(quote.strip().strip(marks))[0])
    assert not text[s].isspace() and not text[e - 1].isspace()


def test_find_quote_plain():
    text = "Intro. The Agreement may not be assigned. End."
    q = "The Agreement may not be assigned."
    assert find_quote(text, q) == (7, 7 + len(q))


def test_find_quote_extra_whitespace_and_newlines_in_contract():
    text = "Intro.\n\nThe  Agreement\n   may not\tbe\r\nassigned without consent. End."
    q = "The Agreement may not be assigned without consent."
    got = find_quote(text, q)
    assert_exact(text, q, got)
    assert text[got[0]:got[1]].startswith("The  Agreement\n")
    assert text[got[0]:got[1]].endswith("consent.")


def test_find_quote_extra_whitespace_in_quote():
    text = "A. Neither party shall assign this Agreement. B."
    q = "  Neither  party\nshall   assign this Agreement.  "
    got = find_quote(text, q)
    assert text[got[0]:got[1]] == "Neither party shall assign this Agreement."


def test_find_quote_curly_quotes_both_ways():
    text = f"Here {LDQ}Change of Control{RDQ} means the Company{RSQ}s merger. Next."
    q = "\"Change of Control\" means the Company's merger."
    got = find_quote(text, q)
    assert text[got[0]:got[1]] == f"{LDQ}Change of Control{RDQ} means the Company{RSQ}s merger."
    # curly in the quote, straight in the text
    text2 = "Here \"Change of Control\" means the Company's merger."
    q2 = f"{LDQ}Change of Control{RDQ} means the Company{RSQ}s merger."
    got2 = find_quote(text2, q2)
    assert text2[got2[0]:got2[1]] == "\"Change of Control\" means the Company's merger."


def test_find_quote_strips_quote_marks_added_by_model():
    text = "A. Licensee shall not sublicense. B."
    for q in ['"Licensee shall not sublicense."', f"{LDQ}Licensee shall not sublicense.{RDQ}",
              "'Licensee shall not sublicense.'", ' "Licensee shall not sublicense." ']:
        got = find_quote(text, q)
        assert text[got[0]:got[1]] == "Licensee shall not sublicense.", q


def test_find_quote_keeps_real_leading_quote_mark():
    text = 'Defs. "Affiliate" means any entity. More.'
    q = '"Affiliate" means any entity.'
    got = find_quote(text, q)
    assert text[got[0]:got[1]] == '"Affiliate" means any entity.'


def test_find_quote_not_found_and_no_lowercasing():
    text = "The Agreement may not be assigned."
    assert find_quote(text, "the agreement may not be assigned.") is None
    assert find_quote(text, "Something else entirely.") is None
    assert find_quote(text, "   ") is None
    assert find_quote(text, '""') is None


def test_find_quote_hint_picks_occurrence_inside_chunk():
    sent = "Neither party may assign this Agreement."
    text = f"{sent} Filler words here. {sent} End."
    first = text.index(sent)
    second = text.index(sent, first + 1)
    assert find_quote(text, sent) == (first, first + len(sent))
    assert find_quote(text, sent, hint=(second - 5, len(text))) == (second, second + len(sent))
    assert find_quote(text, sent, hint=(0, 20)) == (first, first + len(sent))
    # no occurrence inside: one overlapping the hint, else the first
    assert find_quote(text, sent, hint=(second + 3, len(text))) == (second, second + len(sent))
    assert find_quote(text, sent, hint=(first + len(sent) + 1, second - 1)) == (first, first + len(sent))


def test_find_quote_offsets_normalise_to_quote_many_cases():
    text = (f"1. {LDQ}Term{RDQ}  means\n\nthe period.\n\t2. The Company{RSQ}s rights\n"
            "may not be   assigned.\r\n3. End  of  text.")
    quotes = [
        "\"Term\" means the period.",
        "The Company's rights may not be assigned.",
        "assigned. 3. End of text.",
        f"2. The Company{RSQ}s rights",
        "End of text.",
    ]
    for q in quotes:
        assert_exact(text, q, find_quote(text, q))


def test_normalise_index_maps_back():
    s = f"a  \n b{LDQ}c"
    norm, index = normalise(s)
    assert norm == 'a b"c'
    assert [s[i] for i in index] == ["a", " ", "b", LDQ, "c"]


# Ollama client


class FakeTransport:
    def __init__(self, answers):
        self.answers = list(answers)
        self.sent = []

    def __call__(self, url, payload, timeout):
        self.sent.append((url, json.loads(json.dumps(payload)), timeout))
        content = self.answers.pop(0)
        if isinstance(content, dict) and "message" in content:
            return content
        return {"message": {"role": "assistant", "content": json.dumps(content)},
                "done": True, "done_reason": "stop",
                "prompt_eval_count": 500, "eval_count": 20, "total_duration": 123456}


def test_client_sends_right_request(monkeypatch):
    monkeypatch.delenv("OLLAMA_HOST", raising=False)
    t = FakeTransport([{"quotes": ["x"]}])
    c = OllamaClient("qwen3.5:9b-q4_K_M", num_ctx=4096, transport=t)
    msgs = [{"role": "user", "content": "hi"}]
    parsed, meta = c.chat(msgs, review.PER_TYPE_SCHEMA)
    url, payload, timeout = t.sent[0]
    assert url == "http://localhost:11434/api/chat"
    assert payload == {
        "model": "qwen3.5:9b-q4_K_M",
        "messages": msgs,
        "stream": False,
        "think": False,
        "format": review.PER_TYPE_SCHEMA,
        "options": {"temperature": 0, "seed": 42, "num_ctx": 4096},
    }
    assert timeout >= 300
    assert parsed == {"quotes": ["x"]}
    assert meta == {"prompt_eval_count": 500, "eval_count": 20, "total_duration": 123456}


def test_client_host_from_env(monkeypatch):
    monkeypatch.setenv("OLLAMA_HOST", "127.0.0.1:11500")
    t = FakeTransport([{"quotes": []}])
    OllamaClient("m", transport=t).chat([], {})
    assert t.sent[0][0] == "http://127.0.0.1:11500/api/chat"


@pytest.mark.parametrize("count", [8192, 9000])
def test_client_raises_when_prompt_fills_context(count):
    resp = {"message": {"content": "{\"quotes\": []}"}, "done_reason": "stop",
            "prompt_eval_count": count, "eval_count": 3, "total_duration": 1}
    c = OllamaClient("m", num_ctx=8192, transport=FakeTransport([resp]))
    with pytest.raises(PromptTooLong):
        c.chat([], {})


def test_client_raises_on_missing_count_length_stop_and_bad_json():
    base = {"message": {"content": "{\"quotes\": []}"}, "done_reason": "stop", "eval_count": 3}
    with pytest.raises(PromptTooLong):
        OllamaClient("m", transport=FakeTransport([dict(base)])).chat([], {})
    with pytest.raises(PromptTooLong):
        OllamaClient("m", transport=FakeTransport([{**base, "prompt_eval_count": 10, "done_reason": "length"}])).chat([], {})
    with pytest.raises(ValueError):
        OllamaClient("m", transport=FakeTransport([{**base, "prompt_eval_count": 10,
                                                     "message": {"content": "{\"quotes\": [\"x"}}])).chat([], {})
    ok = OllamaClient("m", num_ctx=8192, transport=FakeTransport([{**base, "prompt_eval_count": 8191}]))
    assert ok.chat([], {})[0] == {"quotes": []}


def test_prompts_carry_definition_and_schema():
    m = review.per_type_messages(CLAUSES[1], "EXCERPT")
    assert "Clause type: Anti-Assignment" in m[0]["content"]
    assert "Definition of Anti-Assignment." in m[0]["content"]
    assert '{"quotes": ["..."]}' in m[0]["content"]
    assert m[1] == {"role": "user", "content": "Contract excerpt:\n\nEXCERPT"}
    a = review.all_types_messages(CLAUSES, "EXCERPT")
    for n in CLAUSE_TYPES:
        assert f"Clause type: {n}" in a[0]["content"]
    assert '{"clauses": [{"type": "...", "quote": "..."}]}' in a[0]["content"]
    schema = review.all_types_schema(CLAUSE_TYPES)
    assert schema["properties"]["clauses"]["items"]["properties"]["type"]["enum"] == CLAUSE_TYPES


# review_contract


class ScriptedClient:
    """Answers by looking at the excerpt: returns quotes that occur in it."""

    def __init__(self, rules):
        self.rules = rules  # list of (clause type, quote, condition on excerpt)
        self.calls = []

    def chat(self, messages, schema):
        system, user = messages[0]["content"], messages[1]["content"]
        excerpt = user.split("\n\n", 1)[1]
        self.calls.append((system, excerpt))
        meta = {"prompt_eval_count": 100, "eval_count": 10, "total_duration": 5}
        if "quotes" in schema["properties"]:
            ctype = re.search(r"Clause type: (.+)", system).group(1)
            return {"quotes": [q for t, q, cond in self.rules if t == ctype and cond(excerpt)]}, meta
        return {"clauses": [{"type": t, "quote": q} for t, q, cond in self.rules if cond(excerpt)]}, meta


def long_contract():
    words = [f"w{i}" for i in range(2000)]
    text = " ".join(words)
    return Contract("C1", text), text


def test_review_merges_overlapping_quotes_across_chunk_border():
    contract, text = long_contract()
    ranges = chunk(text)
    assert len(ranges) == 2
    border = ranges[0][1]
    assert text[ranges[1][0]:].startswith("w1000 ")
    first_part = text[text.index("w1150 "):border]  # w1150 to w1199, the end of chunk 1
    second_part = text[text.index("w1180 "):text.index(" w1300")]  # w1180 to w1299, only in chunk 2
    rules = [
        ("Anti-Assignment", first_part, lambda ex: ex.endswith(first_part) and "w1200" not in ex),
        ("Anti-Assignment", second_part, lambda ex: second_part in ex),
        ("Exclusivity", "w5 w6 w7", lambda ex: "w5 w6 w7" in ex),
        ("Exclusivity", "w8 w9", lambda ex: "w8 w9 " in ex),  # a space apart from "w5 w6 w7": not merged
        ("Non-Compete", "made up sentence.", lambda ex: True),
    ]
    client = ScriptedClient(rules)
    findings, seconds, calls = review_contract(contract, CLAUSES, client, mode="per_type")
    assert len(calls) == 2 * 4
    assert calls[0]["chunk"] == list(ranges[0]) and calls[0]["clause_type"] == "Change of Control"
    assert calls[0]["prompt_eval_count"] == 100
    assert seconds >= 0

    aa = [f for f in findings if f.clause_type == "Anti-Assignment"]
    assert len(aa) == 1
    f = aa[0]
    assert f.verified
    assert (f.start, f.end) == (text.index("w1150 "), text.index(" w1300"))
    assert f.quote == text[f.start:f.end]

    ex = [f for f in findings if f.clause_type == "Exclusivity"]
    assert [(f.quote, f.verified) for f in ex] == [("w5 w6 w7", True), ("w8 w9", True)]

    nc = [f for f in findings if f.clause_type == "Non-Compete"]
    assert nc == [Finding("C1", "Non-Compete", "made up sentence.", None, None, False)]  # once, not twice
    assert not [f for f in findings if f.clause_type == "Change of Control"]


def test_review_merges_touching_spans_and_keeps_verified_text_slice():
    text = f"Start. The Company{RSQ}s shares may not be sold.Nor assigned. End."
    contract = Contract("C2", text)
    rules = [
        ("Change of Control", "The Company's shares may not be sold.", lambda ex: True),
        ("Change of Control", "Nor assigned.", lambda ex: True),
    ]
    findings, _, _ = review_contract(contract, CLAUSES, ScriptedClient(rules))
    assert len(findings) == 1
    assert findings[0].quote == f"The Company{RSQ}s shares may not be sold.Nor assigned."


def test_review_all_types_mode():
    text = "A. Neither party may assign. B. Supplier is the exclusive supplier. C."
    rules = [
        ("Anti-Assignment", "Neither party may assign.", lambda ex: True),
        ("Exclusivity", "Supplier is the exclusive supplier.", lambda ex: True),
        ("Exclusivity", "Not in the text.", lambda ex: True),
    ]
    client = ScriptedClient(rules)
    findings, _, calls = review_contract(Contract("C3", text), CLAUSES, client, mode="all_types")
    assert len(calls) == 1 and calls[0]["clause_type"] == "all"
    got = {(f.clause_type, f.verified) for f in findings}
    assert got == {("Anti-Assignment", True), ("Exclusivity", True), ("Exclusivity", False)}


def test_review_rejects_unknown_mode():
    with pytest.raises(ValueError):
        review_contract(Contract("C", "x"), CLAUSES, ScriptedClient([]), mode="other")


# run


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def test_run_writes_spec_lines_and_resumes(tmp_path):
    contracts = [Contract(f"K{i}", f"Intro. Neither party may assign {i}. End.") for i in range(3)]
    rules = [("Anti-Assignment", "Neither party may assign", lambda ex: True)]
    out = tmp_path / "runs" / "model-dev.jsonl"

    client = ScriptedClient(rules)
    res = run(contracts[:2], CLAUSES, client, "per_type", out)
    assert res == {"reviewed": 2, "skipped": 0}
    rows = read_jsonl(out)
    assert [r["type"] for r in rows] == ["finding", "timing", "finding", "timing"]
    assert set(rows[0]) == {"contract_id", "clause_type", "quote", "start", "end", "verified", "type"}
    assert rows[0]["contract_id"] == "K0" and rows[0]["verified"] is True
    assert set(rows[1]) == {"contract_id", "seconds", "type"}

    # a stopped run: a finding line of K2 without its timing line, and a cut line
    with open(out, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({**rows[0], "contract_id": "K2"}) + "\n")
        fh.write('{"contract_id": "K2", "cla')

    client2 = ScriptedClient(rules)
    res = run(contracts, CLAUSES, client2, "per_type", out)
    assert res == {"reviewed": 1, "skipped": 2}
    assert len(client2.calls) == 4  # only K2 was asked
    rows = read_jsonl(out)
    assert [(r["contract_id"], r["type"]) for r in rows] == [
        ("K0", "finding"), ("K0", "timing"), ("K1", "finding"), ("K1", "timing"),
        ("K2", "finding"), ("K2", "timing"),
    ]

    calls_log = read_jsonl(review.calls_path_for(out))
    assert len(calls_log) == 12
    assert calls_log[0]["contract_id"] == "K0" and "chunk" in calls_log[0]

    # loads with the scorer's reader
    from beding.score import load_run
    findings, timings = load_run(out)
    assert len(findings) == 3 and set(timings) == {"K0", "K1", "K2"}


# render_table


def test_render_table():
    long_quote = " ".join(f"word{i}" for i in range(60))
    text = f"Pre. {long_quote} Mid. No | assignment. End."
    contract = Contract("Deal 1", text)
    s1 = text.index("word0")
    e1 = s1 + len(long_quote)
    s2 = text.index("No |")
    e2 = s2 + len("No | assignment.")
    findings = [
        Finding("Deal 1", "Anti-Assignment", text[s2:e2], s2, e2, True),
        Finding("Deal 1", "Anti-Assignment", long_quote, s1, e1, True),
        Finding("Deal 1", "Exclusivity", "not in text", None, None, False),
        Finding("Deal 1", "Non-Compete", "also not", None, None, False),
        Finding("Other", "Non-Compete", "x", 0, 1, True),
    ]
    out = render_table(contract, findings, CLAUSES)
    lines = out.splitlines()
    assert lines[0] == "## Deal 1"
    assert lines[2] == "| Clause type | Result | Quote | Offsets | Quote verified | Lawyer check |"
    assert lines[4] == "| Change of Control | Not found |  |  |  |  |"
    short = " ".join(f"word{i}" for i in range(40)) + " ..."
    assert lines[5] == (f"| Anti-Assignment | Found | {short}<br>No \\| assignment. | "
                        f"{s1}-{e1}<br>{s2}-{e2} | yes<br>yes |  |")
    assert lines[6] == "| Exclusivity | Not found |  |  |  |  |"
    assert lines[7] == "| Non-Compete | Not found |  |  |  |  |"
    assert lines[-1] == "Unverified quotes dropped: 2"
    assert "\u2014" not in out and "\u2013" not in out


# layout residue

def _exact(text, quote):
    hit = find_quote(text, quote)
    assert hit is not None
    s, e = hit
    assert text[s] == quote[0] and text[e - 1] == quote[-1]
    return s, e


def test_layout_line_inside_sentence_verifies_with_offsets():
    text = "xx the bene fit of the NTL -------------- intellectual property yy"
    quote = "fit of the NTL intellectual property"
    s, e = _exact(text, quote)
    assert text[s:e] == "fit of the NTL -------------- intellectual property"
    text2 = "Agreement are ---------------- personal to that Party."
    assert find_quote(text2, "Agreement are personal to that Party") == (0, len(text2) - 1)


def test_split_hyphen_verifies_both_ways():
    text = "It is non-transferable, non- assignable, indivisible."
    s, e = _exact(text, "non-transferable, non-assignable, indivisible")
    assert text[s:e] == "non-transferable, non- assignable, indivisible"
    assert find_quote("non-assignable here", "non- assignable here") == (0, 19)


def test_real_differences_do_not_verify():
    assert find_quote("to a Competitor (as defined", "to a Competitors (as defined") is None
    assert find_quote("fit of the NTL ----- intellectual property", "fit of the NTL property") is None
    assert find_quote("a b c", "a c") is None


def test_two_dashes_are_kept():
    assert normalise("a -- b")[0] == "a -- b"
    assert normalise("a == b")[0] == "a == b"
    assert normalise("a --- b")[0] == "a b"
    assert find_quote("a -- b", "a b") is None


def test_normalise_index_exact_with_layout():
    s = "ab ---- cd non- ef"
    norm, index = normalise(s)
    assert norm == "ab cd non-ef"
    assert len(index) == len(norm)
    assert s[index[norm.index("cd")]] == "c" and s[index[norm.index("ef")]] == "e"


def test_recheck_verifies_and_merges():
    from beding.review import recheck
    text = "Start. This is personal to ---------- that Party and more. Tail text here."
    good = text[text.index("This"):text.index(" Tail")]
    first = Finding("c1", "Anti-Assignment", good, text.index("This"), text.index(" Tail"), True)
    late = Finding("c1", "Anti-Assignment", "personal to that Party", None, None, False)
    miss = Finding("c1", "Anti-Assignment", "not in the text", None, None, False)
    out = recheck({"c1": text}, [first, late, miss])
    ver = [f for f in out if f.verified]
    assert len(ver) == 1 and (ver[0].start, ver[0].end) == (first.start, first.end)
    assert [f.quote for f in out if not f.verified] == ["not in the text"]
    only = recheck({"c1": text}, [late])
    assert only[0].verified and text[only[0].start:only[0].end] == "personal to ---------- that Party"


def test_layout_run_between_letters_without_spaces():
    from beding.review import find_quote, normalise
    text = "the term-----of this Agreement"
    norm, idx = normalise(text)
    assert norm == "the term of this Agreement"
    assert len(idx) == len(norm)
    assert find_quote(text, "term of this") == (4, len("the term-----of this"))


# prompt versions

V1_PER_TYPE = """You read an excerpt of a contract and find clauses of one type.

Clause type: Anti-Assignment
Definition: Definition of Anti-Assignment.

Return the exact sentences of the excerpt that are a clause of this type. Copy each one word for word from the excerpt, at most 150 words each. Return nothing else. If the excerpt has no such clause, return an empty list.

Answer in JSON: {"quotes": ["..."]}"""


def test_v1_prompt_text_is_unchanged():
    assert review.per_type_messages(CLAUSES[1], "EXCERPT", "v1")[0]["content"] == V1_PER_TYPE
    a = review.all_types_messages(CLAUSES, "EXCERPT", "v1")[0]["content"]
    assert "Not this type" not in a
    assert "Clause type: Exclusivity\nDefinition: Definition of Exclusivity.\n\nClause type: Non-Compete" in a


def test_v2_adds_not_this_lines_of_its_own_type_only():
    for c in CLAUSES:
        system = review.per_type_messages(c, "EXCERPT", "v2")[0]["content"]
        assert system.startswith(f"You read an excerpt of a contract and find clauses of one type.\n\n"
                                 f"Clause type: {c['name']}\nDefinition: {c['description']}\n\nNot this type:\n- ")
        for item in review.NOT_THIS_V2[c["name"]]:
            assert f"- {item}\n" in system
        others = [x for n, xs in review.NOT_THIS_V2.items() if n != c["name"] for x in xs]
        assert not any(x in system for x in others)
    a = review.all_types_messages(CLAUSES, "EXCERPT", "v2")[0]["content"]
    assert a.count("Not this type:") == len(CLAUSE_TYPES)
    assert "Non-Transferable License" in a and "Covenant Not to Sue" in a


def test_prompt_texts_have_no_long_dashes():
    for v in review.PROMPTS:
        for mode_text in (review.per_type_messages(CLAUSES[0], "E", v), review.all_types_messages(CLAUSES, "E", v)):
            assert not re.search("[\\u2013\\u2014\\u2212]", mode_text[0]["content"])


def test_unknown_prompt_is_rejected():
    with pytest.raises(ValueError):
        review.per_type_messages(CLAUSES[0], "E", "v9")
    with pytest.raises(ValueError):
        review_contract(Contract("C", "x"), CLAUSES, ScriptedClient([]), prompt="v9")


def test_review_and_run_use_the_chosen_prompt(tmp_path):
    text = "A. Neither party may assign. B."
    client = ScriptedClient([("Anti-Assignment", "Neither party may assign.", lambda ex: True)])
    findings, _, _ = review_contract(Contract("C", text), CLAUSES, client, prompt="v2")
    assert findings[0].verified
    assert all("Not this type:" in system for system, _ in client.calls)
    client = ScriptedClient([])
    run([Contract("C", text)], CLAUSES, client, "all_types", tmp_path / "r.jsonl", prompt="v2")
    assert "Not this type:" in client.calls[0][0]
    client = ScriptedClient([])
    review_contract(Contract("C", text), CLAUSES, client)
    assert all(("Not this type:" in s) == (review.FROZEN_PROMPT != "v1") for s, _ in client.calls)


def test_v3_keeps_v2_lines_and_adds_its_own():
    for c in CLAUSES:
        v2 = review.per_type_messages(c, "E", "v2")[0]["content"]
        v3 = review.per_type_messages(c, "E", "v3")[0]["content"]
        for item in review.NOT_THIS_V2[c["name"]]:
            assert f"- {item}\n" in v3
        assert set(review.NOT_THIS_V3[c["name"]]) >= set(review.NOT_THIS_V2[c["name"]])
        assert (v2 == v3) == (c["name"] == "Change of Control")
