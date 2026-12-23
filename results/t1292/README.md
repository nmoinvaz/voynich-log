# T1292: independent recount of T819

**Verdict: supported.** All 96 deciding rows of `checks.csv` pass under the reviewed
code's conventions. F757 (T661) falls under its bar in all three readings. F732, F763
and F857 (ZL3b) meet theirs.

This rests on one convention the plan leaves open (unstated step 4). Read literally as
30% of the planted total, T661's weak control gives about 0.1 detections in 20, not
T819's 8, 4 and 9, and those three deciding rows fail (`checks_weak_literal.csv`). The
reviewed code keeps 30% of the planted excess. That reading was in the code before my
first reviewed run, which I had written without it; the three failures showed the miss.
No tolerance was changed.

| Finding | Reading | T819 binomial /20 | Recount expected /20 | T819 /200 | Recount /200 |
|---|---|---:|---:|---:|---:|
| F732 | ZL3b | 20 | 19.97 | 199 | 199.7 |
| F757 | ZL3b | 10 | 11.5 | 117 | 115.0 |
| F757 | IT2a | 13 | 10.2 | 93 | 101.5 |
| F757 | GC2a | 5 | 9.5 | 88 | 94.6 |
| F763 | ZL3b, IT2a, GC2a | 20 | 20 | 200 | 200 |
| F857 | ZL3b A | 18 | 17.4 | 173 | 173.9 |
| F857 | ZL3b B | 19 | 17.7 | 183 | 177.2 |

Exact values match: 3,939 eligible openings, 197, 158, 624 and 374 edges, ceilings
131/127/124 and targets 128/126/124.

## What ran

Python 3.14, standard library, one process, `nice -n 10`, `-I -B`, from the worktree root.

| Command | Exit |
|---|---:|
| `scripts/t1292_recount.py SCRATCH/blind t653 t661` | 0 |
| `scripts/t1292_recount.py SCRATCH/blind t765` | 0 |
| `scripts/t1292_recount.py SCRATCH/blind t679` | 0 |
| `scripts/t1292_reviewed.py results/t1292/reviewed t653 t661 t765 t679` | 0 |
| the same into a second folder | 0 |
| `scripts/t1292_reviewed.py ... t661` twice, after the weak-plant convention | 0 |
| `scripts/t1292_checks.py results/t1292/reviewed results/t1292/checks.csv` | 0 |
| the same from the second folder | 0 |

`cmp` of the two reviewed runs and the two `checks.csv` files: identical. The blind
T653 and T661 outputs still reproduce from the edited script.

T653 and T661 rates are exact laws. T765 uses 4,000 plants per form and 50,000 null
exchanges. T679 uses 200 plants per form.

## Order of work

The plan and the blind pass (`blind/`) were pushed before any T819 or gated-task script
or output was opened. Seen before counting: findings rows matching "F921", which also
showed F757, F857 and F1199 (a rerun of T819 that already reports the GC2a slip below).

The blind pass differs in unit counts (`unstated.csv`, steps 1 to 3 and 5). It also
planted T679 on the observed words, where the T679 plan says shuffled bases. That was
my slip, not an unstated step. It changed no detection count.

## Not deciding, failed

| Row | T819 | Recount | Note |
|---|---:|---:|---|
| F757 GC2a mean plus 26 equals target | 124 | 125 | text slip 1 |
| F857 IT2a A, B needed gain | 0.029 | 0.028 | T819's sentence speaks of ZL3b, which matches |

## Text slips in results/t819/README.md

1. Line 51: "(mean + 26 triples: 128, 126, 124)". GC2a's mean plus 26 is 125; the 124 is
   the ceiling, so its plant is the mean plus about 25.4. Already noted by T1113.
2. Line 51: a binomial goal "lands above that ceiling 30 to 70% of the time". The exact
   chances are 37.1, 44.0 and 47.6%. T819's own 200 draws per reading give 36 to 50%.
   30 to 70% is the spread of its first 20-draw runs (6, 9 and 14 misses).
3. Line 53: "At 86.5% per draw, the chance of 16 or more in 20 is 88% for A and 98% for
   B." The 98% is at B's 91.5%, not 86.5%.

## Not recounted

T819's controls on its own code (fixed mode reproducing logged tables, its swap loop
equaling `Test.plant`, the rerun identity F921 cites) and its wall times. The recount
does not run that code. None of them is a deciding row.
