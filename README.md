# Beding

A small open model reads commercial contracts on a laptop and flags four clauses that matter in a deal, with no data leaving the machine. This repo measures how well it does that, next to a plain keyword search, against labels made under lawyers' supervision.

<p align="center">
  <img src="assets/cover-2x1.png" alt="Beding: deal clauses found in contracts by an open model on a laptop, with no data leaving the machine" width="100%">
</p>

<h3 align="center">
  <a href="https://kaangoker.dev/beding/">See the results page</a>
</h3>

---

## In plain words

In a deal review, someone reads every contract of the target company to find a few clauses, such as what happens to a contract when the company changes hands. Cloud legal platforms already extract clauses like these with AI, on the provider's servers. A law firm may want to keep client documents on its own machines instead, for professional secrecy, for control over where the data is kept, or for cost. Beding takes a first, measured step: it moves one such task onto the firm's own hardware. A small open model finds four deal clauses on an 8 GB laptop GPU, and nothing leaves the machine. On 102 public contracts, it found 131 of 154 labeled clauses, about as many as a keyword search (136), and gave a reviewer less than half as much to read.

It is a first pass for a lawyer to check, not legal advice.

## The four clauses

The definitions come from CUAD, a public set of 510 contracts labeled under the supervision of experienced lawyers. CUAD has 41 clause types; Beding looks at four that matter when a company changes hands.

| Clause | What it means | Why it matters in a deal |
| --- | --- | --- |
| Change of Control | If a party is merged, sold or taken over, the other party may end the contract, or must consent or be told first. | A buyer needs to know which contracts the other side can end or must approve after the deal. |
| Anti-Assignment | A party needs the other party's consent, or must give notice, before it hands the contract over to a third party. | If the deal moves contracts to a new owner, these are the ones that need consent or notice first. |
| Exclusivity | A party deals only with the other party: it buys all of certain goods or services from it, or may not sell, license or work with others. This can hold during the contract, after it ends, or both. | It limits who the business can buy from, sell to or work with. |
| Non-Compete | A party may not compete with the other party, or may not operate in a certain region or business sector. | It limits where and in which business the company can operate. |

## What you get for each contract

For each contract, Beding gives one row per clause type with the quotes it found. This is the table for one test contract, a supply agreement, as `beding review` prints it. The quotes are cut short here; the tool shows up to 40 words of each.

| Clause type | Result | Quote | Offsets | Quote verified | Lawyer check |
| --- | --- | --- | --- | --- | --- |
| Change of Control | Found | (e) If control of either party shall pass from the present shareholders or owners or controllers to other persons ...<br>(f) Either parties voting stock is transferred to any third party ... | 10010-10201<br>10202-10413 | yes<br>yes |  |
| Anti-Assignment | Found | (d) On either party assigning or attempting to assign this agreement without the prior written consent of the other party.<br>14.6 Assignment The Manufacturer may not transfer or assign any of its rights or obligations ...<br>The Customer may not freely transfer or assign its rights or obligations ... | 9748-9870<br>14930-15094<br>15095-15243 | yes<br>yes<br>yes |  |
| Exclusivity | Found | a. The Manufacturer wishes to appoint the Customer to be the sole and exclusive agent ...<br>3.6 Sale of Product The Manufacturer covenants not to sell any product listed in this agreement ...<br>13.1 The Manufacturer hereby appoints the Customer to be the sole and exclusive agent ...<br>13.2 The Manufacturer grants exclusive rights to the Customer for the term of ten (10) years ... | 724-933<br>4253-4475<br>12327-12633<br>12634-12915 | yes<br>yes<br>yes<br>yes |  |
| Non-Compete | Found | The Manufacturer covenants not to sell any product listed in this agreement ... | 4273-4475 | yes |  |

Unverified quotes dropped: 1

- **Offsets**: where the quote starts and ends in the contract text, counted in characters, so a reviewer can go to it.
- **Quote verified**: the quote is in the contract word for word. Quotes that are not are dropped and counted on the last line.
- **Lawyer check**: left empty for the reviewer.

The Non-Compete row on this contract is a miss. The quote is a ban on selling the listed products to anyone else, and the labeled Non-Compete clause is another sentence. It is one of the 23 misses in [results/errors.md](results/errors.md).

The results page shows the numbers per clause type and the same contract, with what the model flagged and what it missed:

<p align="center">
  <img src="assets/screenshot.png" alt="The results page: the laptop model next to keyword search, overall and per clause type" width="100%">
</p>

## Results

On 102 public contracts labeled under lawyers' supervision, the model found 131 of 154 labeled clauses (85.1%), and 197 of the 654 quotes it showed match a label (30.1%). A keyword search on the same contracts found 136 of 154 (88.3%), but only 251 of the 1,471 sentences it flagged match (17.1%). So the two find about as many clauses, and the model leaves a reviewer less than half as much to read: 6.4 quotes per contract against 14.4.

| | Clauses found | 95% interval | Quotes that match | Quotes to read per contract | Seconds per contract (median) | Data leaves the machine |
| --- | --- | --- | --- | --- | --- | --- |
| Keyword search | 136 of 154 (88.3%) | 82.3 to 92.5 | 251 of 1,471 (17.1%) | 14.4 | 0.0 | No |
| Laptop model | 131 of 154 (85.1%) | 78.6 to 89.8 | 197 of 654 (30.1%) | 6.4 | 15.9 | No |

The model run took 0.84 hours for the 102 contracts.

Per clause type:

| Clause type | Labeled cases | Model found | Model quotes that match | Keyword found | Keyword quotes that match |
| --- | --- | --- | --- | --- | --- |
| Change of Control | 26 | 20 (76.9%) | 34 of 119 (28.6%) | 21 (80.8%) | 33 of 111 (29.7%) |
| Anti-Assignment | 72 | 63 (87.5%) | 88 of 183 (48.1%) | 70 (97.2%) | 119 of 706 (16.9%) |
| Exclusivity | 33 | 32 (97.0%) | 47 of 221 (21.3%) | 28 (84.8%) | 55 of 439 (12.5%) |
| Non-Compete | 23 | 16 (69.6%) | 28 of 131 (21.4%) | 17 (73.9%) | 44 of 215 (20.5%) |

All numbers, per type and per contract, are in [results/RESULTS.md](results/RESULTS.md).

### How to read these numbers

- **A label** is a passage of a contract that CUAD's annotators, working under lawyers' supervision, marked as a clause of one type. The labels are the answer key.
- **Clauses found**: one case is one contract and one clause type that has a label; the 102 contracts hold 154 such cases. A case counts as found when one of the shown quotes overlaps a labeled passage by at least half of the shorter of the two. A quote over 150 words never counts.
- **Quotes that match**: of all the quotes shown, the share that matches a label.
- **Quotes to read per contract**: how much a reviewer has to read.
- **The keyword search** flags every sentence with a word such as "assign", "exclusive" or "change of control". It is the search anyone can do by hand, so it shows what a model has to beat. It finds most clauses too, but it buries them in sentences that only contain the word.
- **The 95% intervals** (Wilson) show the range the true share likely falls in. 154 cases is a small set, so the ranges are wide.

Of the 654 quotes the model showed, 457 match no label, and not all of them are wrong. 65 of them match a label of one of the other three types. In a sample of 20, 10 are another kind of clause that shares a word or topic with the type, and 5 read like a real clause of that type with no label; in a second read of 30 more, 7 were of that kind. CUAD's labels are not complete, and a lawyer has to decide those cases.

On clauses found, the two are close: 136 for the keyword search against 131 for the model, and the two intervals overlap. Where the model helps is the reading load: 6.4 quotes per contract against 14.4.

### Where it misses

- The model missed 23 labeled cases. In 17 of them it quoted the labeled clause. 7 of those quotes run over 150 words, and a quote over 150 words never counts as a match; in 3 of the 7 the labeled clause is itself longer than 150 words.
- The other 10 quotes of a labeled clause failed the word for word check and were dropped. In 8 of them a page number, a page footer or other layout text of the SEC filing sits inside the clause, and the model's copy leaves it out. Across the whole run, 26 of the 44 dropped quotes break at a page number or a footer.
- In 3 missed cases the model gave no quote of that type. In the last 3 it quoted the sentence next to the label (2) or other sentences of the contract (1).
- Of the 20 sampled quotes that match no label, 10 are another kind of clause that shares a word or topic with the type, such as a representation about consents or an indemnity that names "successors and assigns". On the full list of 457, 65 match a label of one of the other three types, 19 run over 150 words and 11 are under 6 words long.
- 5 of the 20 sampled unmatched quotes are marked "for a lawyer": they read like a clause of that type and have no label of that type, for example a promise to use no distributor other than one company for a group of customers. In a second read of 30 more, 7 were of this kind. These may be real clauses that CUAD did not label; I do not rule on that.

The full list, with each quote next to the label, is in [results/errors.md](results/errors.md).

## Moving a cloud task onto your own machine

Beding is a measurement, and the same measurement can run on a firm's own contracts. The numbers above say nothing about those contracts; only a test on them does. `beding run` and `beding score` work on any set of contracts with labels in CUAD's format, so a firm would:

1. **Use its own hardware.** What is measured here is one laptop with an 8 GB GPU. The model and the contracts stay on that machine.
2. **Take its own contracts**, as plain text.
3. **Have its own lawyers label a small test set**: in each contract, mark the passages that are a clause of each type.
4. **Run the model and the keyword search** on that set.
5. **Score both against the lawyers' labels** with the same rule as above, and read the misses and the unmatched quotes one by one.
6. **Decide from those numbers** whether the model is good enough as a first pass on the firm's own contracts.

## Features

-   **Runs on the machine**: the model runs through Ollama on the laptop GPU. There is no API key and no call to an outside service in the review code.
-   **Every quote checked word for word**: a quote the model gives is searched in the contract after folding whitespace, quote marks and the layout lines of the SEC filings. A quote that is not there is dropped and counted.
-   **Scored against lawyer-supervised labels**: the labels are CUAD's, not mine. Where the model and the labels disagree, a lawyer decides.
-   **Measured next to a keyword search**: the same contracts, the same match rule, the same numbers for both.
-   **Frozen before the test run**: the model, the prompt and the match rule were chosen on 30 contracts outside the test set and frozen before the 102 test contracts were run once. See [results/FREEZE.md](results/FREEZE.md).

## How it works

1. **Split**: the contract is cut into parts of about 1,200 words. Each part overlaps the next by 200 words, so a clause is whole in at least one part.
2. **Ask**: for each part and each clause type, the model gets CUAD's definition of the type and a short list of what is not this type. It answers with the exact sentences that are a clause of that type.
3. **Check**: each quote is searched word for word in the contract. Quotes that are not found are dropped.
4. **Merge**: quotes of the same type that overlap, for example where two parts meet, become one.
5. **Score**: the quotes are matched to the CUAD labels and counted.

The model: `gemma4:e4b-it-qat` (Apache 2.0), 4-bit, `num_ctx` 4096, temperature 0, thinking off, on an RTX 3070 Ti Laptop GPU with 8 GB. It was picked from three candidates (`qwen3.5:9b`, `granite4.2:8b`, `gemma4:e4b-it-qat`) by a rule set before the runs; the comparison is in [results/FREEZE.md](results/FREEZE.md).

## A few terms

-   **Open model**: an AI language model whose files anyone can download and run on their own computer.
-   **Running locally**: the model runs on your own machine. The contracts are not sent to any outside server.
-   **GPU**: the graphics chip of a computer. The model runs on it; this one is a laptop GPU with 8 GB of memory.
-   **Ollama**: free software that runs open models on your own machine.
-   **CUAD**: the Contract Understanding Atticus Dataset, 510 public US commercial contracts from SEC filings, labeled with 41 clause types under the supervision of experienced lawyers.
-   **Label**: a passage of a contract that CUAD's annotators marked as a clause of one type.
-   **Keyword search**: flags every sentence that holds one of a few words per clause type. The word lists are in `clauses.yaml`.
-   **Quote check**: each quote the model gives is searched in the contract word for word. A quote that is not in the contract is dropped, so the model cannot show a sentence the contract does not have.

## Limits

-   US contracts in English, from SEC filings. Nothing here is measured on Belgian, Dutch or French contracts.
-   No cloud tool was measured. Nothing here compares the laptop with one.
-   CUAD has been public since 2021, so the model may have seen these contracts in training.
-   CUAD's labels are not complete. A quote that matches no label can still be a real clause; some are listed in the error review.
-   One model, one quantization, one prompt, one 8 GB laptop GPU. Larger open models were not tested.
-   Four clause types out of CUAD's 41.
-   It is a first pass for a lawyer to check, not legal advice.

## Prior work

-   CUAD (Hendrycks et al., 2021, [arXiv:2103.06268](https://arxiv.org/abs/2103.06268)) is the dataset and the labels.
-   ContractEval (Liu et al., 2025, [arXiv:2508.03080](https://arxiv.org/abs/2508.03080)) ran 15 open and 4 closed models on the same 102 test contracts. Its scoring is different, so its numbers are not set next to these. What is different here: an 8 GB laptop, models of 2026, the word for word quote check and the reading load.

## Run it

You need Python 3.12, [uv](https://docs.astral.sh/uv/) and [Ollama](https://ollama.com).

```bash
git clone https://github.com/KaanGoker/beding && cd beding
uv sync
ollama pull gemma4:e4b-it-qat
uv run beding fetch                                   # CUAD into data/
uv run beding review "<contract title or file.txt>"   # the table for one contract
uv run beding run keyword --split test                # keyword search
uv run beding run model --split test                  # the frozen model, resumes if stopped
uv run beding score keyword=results/runs/keyword-test.jsonl \
    model=results/runs/gemma4_e4b_it_qat-per_type-v3-test.jsonl --split test
uv run beding errors results/runs/gemma4_e4b_it_qat-per_type-v3-test.jsonl --split test
uv run pytest
```

## Project structure

```
beding/
├── beding/
│   ├── common.py      shared types
│   ├── data.py        fetch CUAD, load the splits and labels
│   ├── baseline.py    keyword search
│   ├── review.py      chunk, ask the model, check the quotes, merge
│   ├── score.py       match rule, the numbers, Wilson intervals
│   ├── errors.py      the error review sample
│   ├── page.py        a plain results page (the published one in docs/ is edited by hand)
│   └── cli.py         beding fetch, review, run, recheck, score, errors, page
├── clauses.yaml       the four clause types: CUAD's definition and the keyword list
├── results/
│   ├── FREEZE.md      the frozen setup and the dev comparison
│   ├── RESULTS.md     the test results
│   ├── errors.md      the error review
│   └── runs/          every run file, finding by finding
├── docs/index.html    the results page
├── assets/            cover and screenshot
└── tests/
```

## Data and license

The contracts and labels are CUAD v1 by The Atticus Project, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). They are not in this repo; `beding fetch` downloads them. The clause definitions in `clauses.yaml` are CUAD's. See [NOTICE](NOTICE).

## License

The code is under the [MIT License](LICENSE).
