# T1314: recount of T225 (core-pair information)

**Verdict: supported.** Under the reviewed code's convention for the unstated steps, both pair
counts match exactly, all eight deciding excess values are within tolerance, and the best cell is
the same in B. In A it is the same only as the tie F223 states (see below).

## Deciding values

| Row | T225 | Recount | Tolerance |
|---|---:|---:|---:|
| Pairs A | 9,034 | 9,034 | exact |
| Pairs B | 19,539 | 19,539 | exact |
| B a0b0 | +0.186 | +0.185 | 0.008 |
| B a1b0 | +0.235 | +0.236 | 0.012 |
| B a1b1 | +0.239 | +0.239 | 0.013 |
| B a0b1 | +0.208 | +0.206 | 0.010 |
| A a0b0 | +0.079 | +0.085 | 0.010 |
| A a1b1 | +0.141 | +0.138 | 0.022 |
| A a2b1 | +0.142 | +0.134 | 0.022 |
| A a1b0 | +0.118 | +0.121 | 0.018 |
| Best B | a1b1 | a1b1 | same |
| Best A | a2b1 | a1b1 | a2b1 or a1b1 |

The ten other A and B cells also match (checks.csv). F223's model 4, Latin and Timm numbers are out
of scope.

Shuffling with the reviewed code's three seeds (0, 1, 2) in this parse gives all 18 cells to three
decimals (checks.csv, `replay_seeds_0_2`).

## The best cell in A is not stable

With 1,000 shuffles the best A cell is a1b1 (+0.138), not the report's bold a2b1 (+0.134). Splitting
those shuffles into groups of three, as T225 used, picks a1b1 in 71% of groups and a2b1 in 29%
(best_in_3_draws.csv). The plan, written before any count, accepts either cell because F223 says the
two are tied. A reading that demands the bold a2b1 alone would fail here
(results/t225.md:10).

"About one glyph adapts at each end" holds for B's a1b1. B's a1b0 is 0.004 behind it.

## Unstated steps

unstated.csv gives each alternative's effect.

| Step | Plan's guess | Reviewed code | Effect of going back |
|---|---|---|---|
| Pages | every page with `$L` | fRos is left out | B pairs +24; no value leaves tolerance |
| Unreadable words | break adjacency | dropped, gap closed | pairs -75 A, -81 B; no value leaves tolerance |
| Loci | paragraph text | same | all loci: no value leaves tolerance |
| Comma | splits words | same | joining moves B by up to -0.053 |
| `<->` | splits words | same | joining moves A by up to -0.021 |
| Glyph units | ch, sh and benched gallows are one | same | raw EVA moves B by up to +0.061 |
| Near copy | edit distance 0 or 1 | same | 0 or 2 changes pairs and takes values out |
| Null | 1,000 shuffles of second words | 3 shuffles, seeds 0-2 | page or line shuffles do not reproduce |

The first-pass parse (first/counts.csv) used the plan's guesses. Its pair counts were 8,959 and
19,482; the two differences above account for all of the gap.

## Notes on T225's text

- results/t225.md and the task row (tasks.csv:226) say pairs are adjacent within lines. The code
  drops unreadable words first (scripts/t130_133.py:20), so 75 A and 81 B pairs join words that are
  not adjacent. No value leaves tolerance without them.
- results/t225.md does not give the number of shuffles. Three is few for a 0.001 margin between A's
  top two cells.

No other slip found.

## Commands

Run from the repository root on a Mac mini (Mac17,16), Python 3.14.10, one process. The issue names
surface-laptop-4 and Python 3.10; the coordinator assigned this machine instead.

| Command | Exit |
|---|---:|
| `nice -n 10 python3.14 -I -B scripts/t1314_count.py results/t1314/first` | 0 |
| `nice -n 10 python3.14 -I -B scripts/t1314_judge.py results/t1314` | 0 |

Each was run again into a scratch folder, and `cmp` found every CSV identical. The count script was
also rerun after `folios` was added to it, with the same first-pass output.

## Order of work

plan.md (b8c776ac) and the first-pass counts (7f91d31b) were pushed before any T225 script, or any
script it imports, was opened. I did not remember T225's code.
