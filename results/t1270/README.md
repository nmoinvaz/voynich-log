# T1270: independent recount of T759

Issue #873. Plan: `plan.md`, committed before any count (df2a55b2). Blind pass: `blind.json`
(eb2bac5f), committed and pushed before any T759 or T658 code was read.

## Verdict: supported

All 83 deciding values match under the reviewed code's parse steps. All 532 rows of `checks.csv`
pass, under the tolerances fixed in the plan. None proved too tight.

| Reading | Value | T759 | Recount |
|---|---|---|---|
| ZL3b | line pairs | 3311 | 3311 |
| ZL3b | seven-pair O / E | 225 / 220.3 | 225 / 220.34 |
| ZL3b | O/E, interval | 1.02, 0.93 to 1.12 | 1.021, 0.928 to 1.118 |
| ZL3b | p | .354 | .360 |
| ZL3b | gate detected | 20 of 20 | rate 1.000 over 2,000 plants |
| ZL3b | near-length O/E, p | 1.17, .005 | 1.172, .0064 |
| IT2a | line pairs | 3277 | 3277 |
| IT2a | seven-pair O / E | 222 / 208.1 | 222 / 208.11 |
| IT2a | O/E, interval | 1.07, 0.97 to 1.17 | 1.067, 0.972 to 1.166 |
| IT2a | p | .118 | .116 |
| IT2a | near-length O/E, p | 1.17, .007 | 1.166, .0058 |

The call under T759's table is "do not pair" in both readings.

## Blind pass

The natural readings gave other counts but the same call. ZL3b had 3386 pairs, O / E 234 / 226.3
and p .265. IT2a had 3345 pairs, 228 / 212.9 and p .094. Near-length p was .004 in both.

## Unstated steps

`unstated.csv` gives each step and the effect of the other choice alone.

| Step T759's plan leaves open | Code's convention |
|---|---|
| Which pages count | only pages with a Currier language (`$L=A` or `B`); the main source of the gap |
| Rosettes page fRos | left out, since page names must be a number and r or v |
| A P line with no readable word | dropped, so its neighbours pair with each other |
| Paragraph start | `<%>` or the `@` locus indicator |
| `<~>` | removed, joining the words on either side |

## Text slips and notes

* `results/t759/README.md:20`: "almost all y, n, r, l, m and other non-class glyphs". y is one of
  the classes, and the upper glyph of y>o and y>d.
* F851 (`findings.csv:852`, caveats): "equal-length split" and "ends of equal-length lines". The
  split is word counts differing by at most one.
* `results/t759/plan.md:15`: says the simulated mean must match the exact total within four standard
  errors. `scripts/t759_ends.py:131` (`stat`) does not check it. The gate checks it for the primary
  rows. The recount checks every row, and all pass.
* `results/t759/plan.md:11` and `t759.md` do not say that the units are limited to Currier A and B
  pages outside fRos.
* `results/t759/README.md:3`: "Gate: `gate_*.json`, committed before any score". The times suggest
  otherwise, though this is an inference. The gate commit 5d3e8a41 is at 04:53:32 and both scores
  finished at 04:53:44. The exchange draws of one reading alone took 34 s here (load about 9).
  Likewise the gates finished 5 s after the plan commit 4e102a7a. No count depends on the order.

## Not checked

F851's "rerun here: ZL score identical" needs numpy, which this recount does not use.

## Exploratory

Run after the results. `scripts/t1270_explore.py` replays T759's exchange draw order with
`Random(759)`. All eight p values come out as printed (`exploratory_replay.txt`).

## What ran

Python 3.14 (`-I -B`), standard library, one process at nice 10, from the worktree root.

| Command | Exit |
|---|---|
| `scripts/t1270_recount.py results/t1270/blind.json` (at eb2bac5f) | 0 |
| `scripts/t1270_steps.py results/t1270/unstated.csv` | 0 |
| `scripts/t1270_recount.py results/t1270/counts.json`, then again to a second file | 0, 0 |
| `scripts/t1270_checks.py` on each of the two, to two files | 0, 0 |
| `cmp` of the two counts files and of the two checks files | 0, 0 |
| `scripts/t1270_explore.py > results/t1270/exploratory_replay.txt` | 0 |

While it was being written, the comparison script stopped or failed rows on its own parsing
errors (table headers, then pair order). Each was fixed without changing a tolerance or a count.

Bootstrap draws use `random.Random`, not numpy's generator, so interval bounds are compared within
tolerance rather than exactly.
