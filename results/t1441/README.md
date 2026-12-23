# T1441: T063 with 1,000-shuffle means under the current reader

**The run fails, so no call is made.** The two seed sets differ in rho by .073 in A and .0205 in B.
The frozen rule allows .02. This is an exploratory follow-up of a recount.

The rule leaves T063's "undecided" call neither confirmed nor overturned by this run.

## Results

Each excess is a mean over 1,000 shuffles. p is from 2,000 permutations. Set 1 uses shuffle seeds
0 to 999, set 2 uses 1000 to 1999.

| Reader | Set | Group | Pages | rho | p |
|---|---:|---|---:|---:|---:|
| current (judged) | 1 | A | 10 | -.3455 | .3108 |
| current (judged) | 2 | A | 10 | -.4182 | .2289 |
| current (judged) | 1 | B | 52 | -.2842 | .0410 |
| current (judged) | 2 | B | 52 | -.2637 | .0580 |
| logged | 1 | A | 11 | -.4455 | .1739 |
| logged | 2 | A | 11 | -.5545 | .1019 |
| logged | 1 | B | 52 | -.2766 | .0500 |
| logged | 2 | B | 52 | -.2611 | .0665 |

## Pass check

| Reader | Group | Difference in rho | Allowed | Pass |
|---|---|---:|---:|---|
| current (judged) | A | .0727 | .02 | no |
| current (judged) | B | .0205 | .02 | no |
| logged | A | .1091 | .02 | no |
| logged | B | .0155 | .02 | yes |

B misses by .0005 on unrounded values, as plan.md fixes the comparison. A fails under any rounding,
so the verdict does not depend on B.

## The call

No call, by the issue's rule. For the record, T063's row applied to any one of the four reader and
seed set pairs would read "undecided": no p is under .01, and every |rho| is over .1.

## Controls

All rows match; see checks.csv.

- T1424's loader with brace letters kept gives the same pages and words as `scripts/vx.py`.
- With 5 shuffles (seeds 0 to 4), the logged reader gives T063's pages, rho and p, and the current
  reader gives T1424's.
- No relative excess is tied, and exact and floating-point ranking agree.

## Why A moves (exploratory, chosen after seeing the results)

Read from pages.csv, current reader.

| Value in A | Set 1 | Set 2 |
|---|---:|---:|
| f101r edge excess | .092984 | .094474 |
| f99r edge excess | .095623 | .093553 |

- No page changes rank on the relative excess between the two sets.
- On edge excess only f101r and f99r trade places. Their gap is about the size of the shuffle noise.
- Those two pages are 6 ranks apart on the relative excess. With 10 pages, that one swap moves rho
  by 12 x 6 / 990 = .073.

So a .02 bar in A asks for nearly identical page ranks, which 1,000 shuffles did not give here.

## Unstated steps

Neither T063's report nor the issue states these.

| Step | Convention | From |
|---|---|---|
| Seeds | per page `Random(s).sample`; permutation seed 0 for set 1, 1000 for set 2 | plan.md |
| Sharing | both excesses use the same shuffles | T063's code |
| Pass comparison | current reader, unrounded rho; differing calls also mean no call | plan.md |
| Words | split at `.`, `,` and `<->`; first of `[a:b]`; a to z only | vx.py |
| Braces | kept (current), deleted (logged) | vx.py, T1424 |
| Pages | paragraph loci, 150 words or more after cleaning | T063's code |
| Relative excess | edit distance 1 in EVA letters, among the 10 words before, same page | T054's code |
| Edge MI | ch, sh and benched gallows as one glyph; pairs run across lines | T063's code |
| Ties | ordinal, in page order | T063's code |
| Relative ranking | exact fractions | plan.md |
| p | two-sided, (hits + 1) / 2001 | T063's code |

T1424's README gives the effect of most of these at 5 shuffles. They were not varied here.

## What ran

Python 3.10.0 standard library, `python -I -B`, one process, below-normal priority, started outside
the terminal. D is `dl/ivtff/ZL3b-n.txt` in the ledger checkout, byte-identical to the research
checkout R's copy, which `vx.py` reads.

| Step | Command | Exit |
|---|---|---:|
| Judged run | `py -3.10 -I -B scripts/t1441_rerun.py D R results/t1441` | 0 |
| Second run | `py -3.10 -I -B scripts/t1441_rerun.py D R <scratch>` | 0 |
| Compare checks.csv, pages.csv, run.txt | `cmp` | 0 |

Plan: ab9088c4, pushed before any count.
