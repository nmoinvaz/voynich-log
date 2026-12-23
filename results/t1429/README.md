# T1429: independent recount of T088 (F091)

**Verdict: supported, under the loader as it ran when T088 was logged.**
Every deciding value matches and the call follows. Under the committed loader (T796 keeps brace letters) the label share prints 60.6%, not 60.8%; the logged value reproduces only with the old loader.

Data: dl/ivtff/ZL3b-n.txt (identical to voynich_20261028/data/ZL3b-n.txt). Script: scripts/t1429_recount.py. Plan: plan.md (written to disk before any count; nothing is committed, as instructed).

## Order of work
1. plan.md with tolerances (10:45).
2. Recount from the task text alone, with a grid of 24 parsing conventions: grid_before_code.tsv (10:46, md5 6f42e3e6...). No convention hit 1,013 with the plan's primary reading (1,042). The nearest (first alternative, braces deleted, `,` splits, alphabetic words only) gave 1,014 labels, 617 hits, 60.8%.
3. Only then read scripts/t088_labels.py and scripts/vx.py. Rebuilt their convention in my own code (code_run). Ran t088_labels.py once for comparison: 1,013, 60.6%, 86.1%, matching my committed-loader replica (60.61%, 86.06%).

## Results
| Value | Logged | Own, logged loader | Tolerance | Status | Deciding |
|---|---|---|---|---|---|
| label tokens | 1,013 | 1,013 | exact | pass | yes |
| label share | 60.8% | 616/1013 = 60.81% | printed digit | pass | yes |
| paragraph share, exact mean over 34,820 tokens | 87.0% | 86.64% | +-1.95 pt | pass | yes |
| paragraph share, 5,000 sample, own seed 1429 | 87.0% | 86.96% | +-2.74 pt | pass | no |
| paragraph share, 5,000 sample, reviewed seed 0 | 87.0% | 86.98% | +-2.74 pt | pass | no |
| labels of 1-3 letters | 18% | 18.07% | printed integer | pass | yes |
| commonest labels | o14 y14 s12 otaly9 ar8 d7 okal7 otar7 | same | exact | pass | yes |
| call: labels below paragraphs | 60.8 < 87.0 | 60.8 < 86.6, gap 25.8 pt = 16.1 SE | > 4 SE | pass | yes |

The 87.0% is a 5,000-token sample. The population mean is 86.6%; the logged value is inside the sampling noise (T088 carries no SE).

### Committed loader beside it
| Value | Logged | Own, committed loader | Status |
|---|---|---|---|
| label tokens | 1,013 | 1,013 | pass |
| label share | 60.8% | 614/1013 = 60.61% | FAIL at printed digit (scripts/vx.py:37 keeps `{..}` letters; scripts/t088_labels.py:15 still deletes them for labels) |
| paragraph share exact / seed 0 sample | 87.0% | 86.24% / 86.06% | within tolerance |

The committed loader is mixed: labels delete brace letters, paragraphs keep them. T088 is one of the eight findings T796 queued for rerun. Its label share is now 60.6%, its paragraph sample 86.1%. The call is unchanged.

Sensitivity: including the 136 fRos label loci (excluded by the page pattern `f\d+[rv]\d?`) gives 1,162 labels, 60.59%, paragraph 86.65%.

## Unstated steps (plan defects, not failing checks)
| Step | Reviewed code's convention | Effect if read the other way |
|---|---|---|
| page unit | `<f\d+[rv]\d?>` page header; fRos excluded | fRos in: 1,162 labels, 60.59% |
| locus type | `[@+*=~&]?L\w?` and `P\w?`; every L subtype is a label | none tested |
| `[a:b]` | first alternative | second: 615 hits (60.7%), otaly 11 |
| `{..}` | letters deleted in labels; deleted in paragraphs when logged, kept since T796 | keep in labels: 610 hits, 60.2% |
| `,` | word break | join: 973-1,001 labels, 54-55% |
| `.` and `<->` | word break | |
| `<~>`, `<!..>`, other `<..>` | removed (no break). No `<~>` falls on a label locus, so no effect | |
| `'`, `?`, `@NNN;` | the whole word is dropped (only `[a-z]+` words kept) | keeping them: 1,042 labels, 58.5-59.2% |
| apostrophe case | one label, `otarodla'y`, is dropped (ZL3b-n.txt:4429) | 1,014 labels |
| glyph units | not used: "1-3 glyph letters" is `len(word) <= 3` in letters | glyph units (cth, ch, sh as one): 21.2% short, not 18% |
| paragraph sample | `random.Random(0).sample` over paragraph tokens in file order, 5,000 draws | any seed lands within tolerance |
| "other pages" | tokens on any other page header, counting all paragraph words | |
| ties in commonest labels | first seen | |

Plan defects: the task and report name neither the `[a-z]+` filter, nor the glyph-unit reading of "1-3 glyph letters", nor the brace convention. The "glyph letters" wording reads as glyph units but the code counts letters.

## Failing cases
- results/t1429/checks.csv rows `committed_label_share` (scripts/vx.py:37) and `n_label_plan_reading` (plan reading with words containing `?` kept; ZL3b-n.txt:4429 is the one apostrophe case that still separates 1,014 from 1,013). Neither decides the verdict.

## Controls
No positive or negative control run: the test is a count recount with no scoring model. The rule needs none.

## Files
plan.md, grid_before_code.tsv, grid.tsv, code_convention.tsv, checks.csv, README.md; scripts/t1429_recount.py. Two runs: checks.csv, grid.tsv and code_convention.tsv byte-identical.

Run: `cd ~/v/vr && nice -n 10 python3 -I -B -u ~/w1032/scripts/t1429_recount.py ~/w1032/dl/ivtff/ZL3b-n.txt ~/w1032/results/t1429`
