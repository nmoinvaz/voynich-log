# T1353: independent recount of T130 (issue 956)

## Verdict

The call stands under every reading: adjacent non-initial lines share their first glyph far less often than a within-paragraph shuffle predicts (A ratio .41 to .42, B .64 to .66, lower-tail p at the 200-draw floor; 20,000 draws give z -8.9 in A and -7.0 in B).

The printed table reproduces only under the logged-era brace reader, which is not the reader in the committed script.

| Reading | Result | Deciding values |
|---|---|---|
| Logged-era: letters inside `{..}` discarded | **supported** | all 10 match (A 1,064 / 5.7% / 13.8% / .42 / floor; B 1,380 / 9.9% / 15.5% / .64 / floor) |
| Committed `zl_lines` in scripts/t130_133.py: letters inside `{..}` kept | **refuted on the exact-count bar** | B pairs 1,379 vs 1,380; A real 5.6% vs 5.7%; B real 10.3% vs 9.9%; B ratio .663 vs .64 (tolerance .018) |

Running the committed script on the same data prints A 1,064, 5.6%, 13.7%, .41 and B 1,379, 10.3%, 15.6%, .66, so the failure is in the repo's code, not in this recount. F124's note and F882 already say the logged-era `vx.lines` discarded brace letters; F128 does not carry that caveat. Per plan.md clause 3, I report both readings and leave the ruling to the coordinator. My lean: supported with the brace-reader caveat added to F128.

## Failing cases (committed reading versus logged-era), file `ZL3b-n.txt`

- B pair set: lines 5156-5157 and 5157-5158 exist only under the logged-era reader; 5156-5158 exists only under the committed one. Line 5157 is `y{c'th}y`: with the letters kept the word fails `[a-z]+` and the line vanishes; discarded, it reads `yy`.
- A real share: equal-glyph status differs at 639-640 (`{co}y` then `ytchor`: first glyph `y` when the braces are discarded, `c` when kept).
- B real share: equal-glyph status differs at 1420-1421, 4927-4928, 5111-5112, 5112-5113, 5113-5114, 5114-5115, 5598-5599 (all begin `{ch'}` or `d{ch'}`).

Full lists: checks.csv, compare/pairs_A.csv and compare/pairs_B.csv.

## Other discrepancies with the text

- The T127 and T130 rows say "within-page line shuffles". The code shuffles the lines inside each paragraph run. A within-page shuffle (unstated.csv, `null`) gives A 15.10% and B 16.71%, outside tolerance, so the printed table follows the code.
- T130's row says only "pairs of two non-initial lines". The code also drops every paragraph with fewer than 4 lines and the first line of each paragraph. Without that rule the pairs are A 1,089 and B 1,512.

## How independent

- Plan.md was committed before any count (6080a453). It was written from the T130 section of results/t130_133.md, the T130 and T127 rows of tasks.csv and F128. I also saw the F124 row while locating F128; its brace-reader note is why `braces` is a toggle.
- The blind pass (scripts/t1353_recount.py, results/t1353/blind/) was committed before I opened scripts/t130_133.py or vx.py. It matched nothing: A 1,089 pairs, 5.5%, 15.18%, .36; B 1,520 pairs, 10.7%, 17.28%, .62. It had no 4-line paragraph rule, shuffled across the whole page and read pages and words more liberally.
- My handover notes from earlier recounts describe shared loaders, so the blind pass is not fully blind to those conventions.
- scripts/t1353_compare.py is my own code that follows the conventions read from t130_133.py and `vx.py`. It imports neither. I ran t130_133.py once, on a scratch copy of the data, only to see what it prints today.

## Unstated steps

Judged reading is the logged-era one. Effect = what changes when only that step flips (unstated.csv has the numbers).

| Step | Taken from the reviewed code | Alternative and effect |
|---|---|---|
| Paragraph rule | A paragraph with 4 or more lines contributes; its first line is dropped; pairs are adjacent lines inside the rest | Keep every paragraph tail (or 3+ lines, same result): pairs A 1,089, B 1,512; B real and ratio fail |
| Shuffle unit | Lines shuffle inside their paragraph run | Within page: shuffled share A 15.10%, B 16.71%; shuffled and ratio fail |
| Word filter | A word counts only if it fully matches `[a-z]+`; a line with none vanishes | Keep any word: A hits 60, B 138; real fails in both |
| Brace letters | Logged-era: letters inside `{..}` discarded (committed code keeps them) | Keep: B pairs 1,379, hits 142, A hits 60; fails. Drop whole word: B pairs 1,379, hits 142; fails |
| Pages | `f\d+[rv]\d?` only | Every `$L=A/B` page: B pairs 1,382; fails |
| Paragraph start | `<%>` in the line, or marker `@`; a page change also starts one | `<%>` only: B pairs 1,385; `@` or `*`: B 1,375; both fail |
| Glyph | First glyph of the first kept word, tokens cth ckh cph cfh ch sh or one letter | First character: A hits 74, B 150; real, shuffled and ratio fail |
| `[a:b]` | First reading, one pass | Repeated until stable: no change |
| `<->` and `<~>` | `<->` separates words; `<~>` is deleted and joins | `<~>` as a gap: no change |
| Loci | Numeric P loci with an optional marker and one more type character | Not toggled |
| p | (1 + draws <= real) / 201; a floor p is .005 | Not toggled |
| Draw stream | Reviewed code seeds 9 and uses `random.sample` per run; mine seeds `1353:judged:A/B` | Reviewed stream replayed beside: A 13.78%, B 15.47% (logged-era) |

Between toggles, the match is robust to nothing but the two no-change rows: the printed counts pin the paragraph rule, word filter, brace reader, page filter and start rule together.

## Beside the judged numbers (logged-era reading)

| Language | Shuffled (200 draws, own seed) | 20 seeds of 200 | Exact null | Reviewed seed 9 | 20,000 draws |
|---|---:|---:|---:|---:|---|
| A | 13.82% (SE .060) | 13.67 to 13.91% | 13.79% | 13.78% | null mean 146.89, sd 9.63, real 61, z -8.92, none at or below real |
| B | 15.39% (SE .061) | 15.28 to 15.53% | 15.42% | 15.47% | null mean 212.78, sd 10.86, real 137, z -6.98, none at or below real |

The exact null is the permutation mean, computed as a fraction; the judged draws sit within 0.03 points of it.

## What ran

| Command | Exit |
|---|---:|
| `t1353_recount.py DL results/t1353/blind` (twice, byte-identical) | 0 |
| `t1353_report.py DL results/t1353 --big 20000` (twice, checks.csv, unstated.csv and summary.txt byte-identical, about 4 min) | 0 |
| `t1353_compare.py DL results/t1353/compare` (twice, byte-identical) | 0 |

`DL` is `../../voynich-log/dl/ivtff` from the worktree. Python 3.10.0, standard library, one process at below-normal priority. Solver hash 73d38a1c (built, not used).
