# Results

One run of the frozen setup ([FREEZE.md](FREEZE.md)) on the 102 contracts of the CUAD test split, 8 Dec 2026, next to the keyword search on the same contracts. Model `gemma4:e4b-it-qat`, prompt v3, `per_type`, `num_ctx` 4096, on an RTX 3070 Ti Laptop GPU (8 GB), the model served locally by Ollama (no data leaves the machine). Total model time 0.84 hours.

The test split was run once; nothing was changed after it.

| System | Clauses found | Interval (95%) | Quotes that match | Quotes per contract (mean, median) | Quotes verified | Median seconds per contract |
| --- | --- | --- | --- | --- | --- | --- |
| Keyword search | 136 of 154 (88.3%) | 82.3 to 92.5 | 251 of 1471 (17.1%) | 14.4, 7.0 | 1471 of 1471 (100.0%) | 0.0 |
| Laptop model | 131 of 154 (85.1%) | 78.6 to 89.8 | 197 of 654 (30.1%) | 6.4, 3.0 | 654 of 698 (93.7%) | 15.9 |

### Keyword search

Contracts: 102. Labeled spans found: 246 of 336 (73.2%).
Total time: 0.00 hours over 102 contracts.

| Clause type | Labeled cases | Found | Interval (95%) | Quotes shown | Quotes that match | Labeled spans found |
| --- | --- | --- | --- | --- | --- | --- |
| Change of Control | 26 | 21 (80.8%) | 62.1 to 91.5 | 111 | 33 (29.7%) | 32 of 62 (51.6%) |
| Anti-Assignment | 72 | 70 (97.2%) | 90.4 to 99.2 | 706 | 119 (16.9%) | 115 of 137 (83.9%) |
| Exclusivity | 33 | 28 (84.8%) | 69.1 to 93.3 | 439 | 55 (12.5%) | 55 of 78 (70.5%) |
| Non-Compete | 23 | 17 (73.9%) | 53.5 to 87.5 | 215 | 44 (20.5%) | 44 of 59 (74.6%) |

### Laptop model

Contracts: 102. Labeled spans found: 200 of 336 (59.5%).
Total time: 0.84 hours over 102 contracts.

| Clause type | Labeled cases | Found | Interval (95%) | Quotes shown | Quotes that match | Labeled spans found |
| --- | --- | --- | --- | --- | --- | --- |
| Change of Control | 26 | 20 (76.9%) | 57.9 to 89.0 | 119 | 34 (28.6%) | 35 of 62 (56.5%) |
| Anti-Assignment | 72 | 63 (87.5%) | 77.9 to 93.3 | 183 | 88 (48.1%) | 88 of 137 (64.2%) |
| Exclusivity | 33 | 32 (97.0%) | 84.7 to 99.5 | 221 | 47 (21.3%) | 48 of 78 (61.5%) |
| Non-Compete | 23 | 16 (69.6%) | 49.1 to 84.4 | 131 | 28 (21.4%) | 29 of 59 (49.2%) |

Run files: `runs/keyword-test.jsonl`, `runs/gemma4_e4b_it_qat-per_type-v3-test.jsonl` (one line per quote, one timing line per contract). Error review: [errors.md](errors.md).
