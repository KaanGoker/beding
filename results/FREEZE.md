# Freeze

The setup below is frozen on the 30 dev contracts before the test run. Nothing here was run on or read from the test split. The freeze stamp (code hash and time) is at the end of this file.

## Model and runtime

- Model: `gemma4:e4b-it-qat` (Ollama library, official tag)
- Digest: `ee665637121887cf3befff38abbb1be4ee117c7db867d97a67e29049ecd7e15f`
- Quantisation: Q4_0, quantisation aware training (QAT); 7.5B parameters as Ollama reports them; file 6.1 GB
- Licence: Apache 2.0 (`ollama show --license`)
- Ollama: 0.35.1
- GPU: NVIDIA GeForce RTX 3070 Ti Laptop GPU, 8 GB; `ollama ps` shows 100% GPU, 3.1 GB
- Mode: `per_type` (one call per chunk and clause type)
- Context: `num_ctx` 4096, set in every call; largest v3 dev prompt 3,797 tokens; a prompt that fills the window is an error
- Chunks: about 1,200 words, 200 words overlap
- Options: temperature 0, seed 42, `think: false`, JSON through Ollama's `format` schema
- Prompt: v3 (below)
- CLI defaults (`beding run model`, `beding review`) are this setup: `review.FROZEN_MODEL`, `FROZEN_MODE`, `FROZEN_NUM_CTX`, `FROZEN_PROMPT`

## The match rule

- A finding is shown only if its quote is found word for word in the contract (after collapsing whitespace, straightening quote marks, removing layout lines of 3 or more of - _ = * and joining "non- assignable").
- A shown finding matches a label span of the same type in the same contract when their overlap is at least half the length of the shorter of the two.
- A quote over 150 words never matches.
- A labeled case (one contract, one type) is found when any shown finding matches any of its spans.

## Dev results (30 dev contracts, 53 labeled cases)

| System | Clauses found | Interval (95%) | Quotes that match | Quotes per contract (mean, median) | Quotes verified | Median seconds per contract |
| --- | --- | --- | --- | --- | --- | --- |
| keyword | 43 of 53 (81.1%) | 68.6 to 89.4 | 81 of 537 (15.1%) | 17.9, 9.0 | 537 of 537 (100.0%) | 0.0 |
| gemma per_type v1 | 49 of 53 (92.5%) | 82.1 to 97.0 | 69 of 348 (19.8%) | 11.6, 9.5 | 348 of 368 (94.6%) | 21.3 |
| gemma per_type v2 | 49 of 53 (92.5%) | 82.1 to 97.0 | 75 of 272 (27.6%) | 9.1, 6.5 | 272 of 290 (93.8%) | 20.7 |
| gemma per_type v3 | 50 of 53 (94.3%) | 84.6 to 98.1 | 74 of 260 (28.5%) | 8.7, 6.5 | 260 of 276 (94.2%) | 20.7 |
| gemma all_types v3 (num_ctx 8192) | 32 of 53 (60.4%) | 46.9 to 72.4 | 48 of 115 (41.7%) | 3.8, 2.0 | 115 of 134 (85.8%) | 8.2 |

- Pick rule: best "quotes that match" with "clauses found" at least 47 of 53 (v1 minus 3 points). v2 and v3 both qualify; v3 has the higher share (28.5% against 27.6%). The gap between v2 and v3 is one quote and is within noise.
- `all_types` with v3 does not fit 4096 tokens (one dev chunk estimated at about 4,350), so it ran once at 8192. It found 32 of 53, far below the 3 point limit, so `per_type` stays.
- The v1 dev run file has no prompt tag: `results/runs/gemma4_e4b_it_qat-per_type-dev.jsonl`. Later runs carry it: `<model>-<mode>-<prompt>-<split>.jsonl`.
- Full per type tables: `results/dev-prompts.md`.

## Prompt versions

- v1: CUAD's category definition only.
- v2: v1 plus a short "Not this type:" list per type.
- v3 (frozen): v2 plus a definition line for Anti-Assignment, Exclusivity and Non-Compete, insolvency for Anti-Assignment and territory limits for Exclusivity.

User message (all versions):

```text
Contract excerpt:

{excerpt}
```

### v3 system messages

#### Change of Control

System message:

```text
You read an excerpt of a contract and find clauses of one type.

Clause type: Change of Control
Definition: Does one party have the right to terminate or is consent or notice required of the counterparty if such party undergoes a change of control, such as a merger, stock sale, transfer of all or substantially all of its assets or business, or assignment by operation of law?

Not this type:
- A definition of the term, such as "Change of Control" means ... or has the meaning set forth in ...
- An assignment clause that asks consent or notice to assign but names no merger, acquisition, sale of the business or change of control (that is Anti-Assignment).
- A clause that the agreement binds the parties' successors and assigns.
- Termination for insolvency, bankruptcy, receivership or liquidation.

Return the exact sentences of the excerpt that are a clause of this type. Copy each one word for word from the excerpt, at most 150 words each. Return nothing else. If the excerpt has no such clause, return an empty list.

Answer in JSON: {"quotes": ["..."]}
```
#### Anti-Assignment

System message:

```text
You read an excerpt of a contract and find clauses of one type.

Clause type: Anti-Assignment
Definition: Is consent or notice required of a party if the contract is assigned to a third party?

Not this type:
- A license grant that calls the license non-transferable or non-assignable (that is Non-Transferable License).
- A clause that the agreement binds or benefits the parties' successors and assigns, with no consent or notice to assign.
- Consent or approval for anything other than assigning or transferring the agreement or rights under it, such as using marks or materials, moving equipment or insurance.
- A definition of a term, such as "Exclusive" means ...
- Insolvency events, such as an assignment for the benefit of creditors.

Return the exact sentences of the excerpt that are a clause of this type. Copy each one word for word from the excerpt, at most 150 words each. Return nothing else. If the excerpt has no such clause, return an empty list.

Answer in JSON: {"quotes": ["..."]}
```
#### Exclusivity

System message:

```text
You read an excerpt of a contract and find clauses of one type.

Clause type: Exclusivity
Definition: Is there an exclusive dealing commitment with the counterparty? This includes a commitment to procure all “requirements” from one party of certain technology, goods, or services or a prohibition on licensing or selling technology, goods or services to third parties, or a prohibition on collaborating or working with other parties), whether during the contract or after the contract ends (or both).

Not this type:
- The word "exclusive" for a remedy, jurisdiction, venue, liability, or ownership of property or intellectual property.
- A non-exclusive license, right or appointment.
- A promise not to challenge or sue over the other party's intellectual property (that is Covenant Not to Sue).
- A definition of a term, such as "Exclusive" means ...
- Limits on selling outside the territory or field.

Return the exact sentences of the excerpt that are a clause of this type. Copy each one word for word from the excerpt, at most 150 words each. Return nothing else. If the excerpt has no such clause, return an empty list.

Answer in JSON: {"quotes": ["..."]}
```
#### Non-Compete

System message:

```text
You read an excerpt of a contract and find clauses of one type.

Clause type: Non-Compete
Definition: Is there a restriction on the ability of a party to compete with the counterparty or operate in a certain geography or business or technology sector?

Not this type:
- Export rules, or limits on the countries or territory where licensed or supplied products may be sold or used.
- A statement that nothing in the agreement limits a party's right to compete or do other business.
- A definition of a term, such as "Exclusive" means ...

Return the exact sentences of the excerpt that are a clause of this type. Copy each one word for word from the excerpt, at most 150 words each. Return nothing else. If the excerpt has no such clause, return an empty list.

Answer in JSON: {"quotes": ["..."]}
```

## Boundary checks on the train labels

Every "Not this type" line was checked against CUAD's own labels on the train split minus the 30 dev contracts (378 contracts, all 41 categories from `CUADv1.json`). A line went in only when the train labels rarely give that kind of text the target type.

Span overlap (spans of A that also match a span of B, same match rule):

| A | B | Count |
| --- | --- | --- |
| Non-Transferable License | Anti-Assignment | 7 of 220 |
| License Grant | Anti-Assignment | 0 of 577 |
| Insurance | Anti-Assignment | 0 of 413 |
| Covenant Not To Sue | Exclusivity | 0 of 112 |
| Covenant Not To Sue | Non-Compete | 2 of 112 |
| Anti-Assignment | Change Of Control | 15 of 477 |
| Exclusivity | Non-Compete | 4 of 304 |
| License Grant | Exclusivity | 79 of 577 (no line added) |
| No-Solicit Of Customers | Non-Compete | 11 of 40 (no line added) |
| Competitive Restriction Exception | Exclusivity | 21 of 90 (no line added) |

Sentence patterns (sentences of the train contracts with the pattern, split on sentence ends; share that matches a label of the type):

| Line | Pattern | Type | Count |
| --- | --- | --- | --- |
| v2 CoC: definition | "Change of Control" means / has the meaning | Change of Control | 3 of 35 |
| v2 CoC: plain assignment | "assign" with no merger, acquisition, control, substantially all, operation of law, sale of | Change of Control | 5 of 2078 |
| (for contrast) | "assign" with one of those words | Change of Control | 30 of 320 |
| v2 CoC: successors | successors and assigns, no merger or control words | Change of Control | 0 of 309 |
| v2 CoC: insolvency | bankrupt, insolven, receiver, liquidat, no control words | Change of Control | 3 of 763 |
| v2 AA: non-transferable license | non-transferable, not transferable | Anti-Assignment | 0 of 138 |
| v2 AA: successors | successors and assigns, no consent or prohibition words | Anti-Assignment | 3 of 266 |
| v2 AA: other consent | consent or approval, no assign, transfer, delegate, subcontract, successor, sublicense | Anti-Assignment | 5 of 4171 |
| v2 Excl: exclusive remedy etc. | exclusive remedy, jurisdiction, venue, liability, property, owner | Exclusivity | 0 of 256 |
| v2 Excl: non-exclusive | non-exclusive with no plain "exclusive" | Exclusivity | 4 of 386 |
| v2 Excl: covenant not to sue | not challenge, contest, oppose; covenant not to sue | Exclusivity | 0 of 20 |
| v2 NC: export | export | Non-Compete | 0 of 265 |
| v2 NC: territory | outside the territory, other than the territory, only in the territory | Non-Compete | 0 of 54 |
| v2 NC: nothing restricts | nothing in this agreement shall limit, restrict, prevent | Non-Compete | 0 of 54 |
| v3 all: definitions | a sentence that opens with "Term" means | CoC / AA / Excl / NC | 1 / 0 / 3 / 1 of 5075 |
| v3 AA: insolvency | assignment for the benefit of creditors | Anti-Assignment | 0 of 99 |
| v3 Excl: territory | outside the territory or field | Exclusivity | 4 of 63 |
| not added | pledge, security interest, mortgage | Anti-Assignment | 19 of 397 |
| not added | delegate, subcontract (no assign) | Anti-Assignment | 17 of 894 |

The sentence split is a simple regular expression, so the counts are approximate; they decide only whether a line goes in.

## Freeze stamp

- Code and clauses hash (sha256 of beding/*.py and clauses.yaml, first 16 hex): 4418e7aa4e25aaf8
- Frozen 2026-12-08 14:30 on the MSI, before any model run on the test split.
