# T1603: blind recount of T103

**Verdict: supported.** Under the reviewed code's convention every deciding value in T103's
report and F100 matches. Re-cut Latin scores +0.98 to +0.99, above the +0.40 bar, so stream rho is
not a melody sign.

**One serious caveat.** The match depends on a tie rule that no report states and that is not
standard Spearman. `scripts/t063_two_processes.py:10-13` ranks tied values 0, 1, 2 in the order
the cells were first seen, instead of giving them their average rank. With average ranks two
deciding values fail:

| Text | T103 / F100 | Ordinal ties (code) | Average ties |
|---|---:|---:|---:|
| Latin syllables | +0.14 | +0.136 | +0.246 |
| Voynich A | +0.46 | +0.459 | +0.471 |
| Voynich B | +0.62 | +0.622 | +0.624 |
| Latin words | +0.09 | +0.089 | +0.094 |

The call does not change either way. The second gate, all three cut texts at or below +0.15, is
not met either way, because re-cut and blocks score +0.98 or more. The +0.14 for syllables should
not be quoted as a Spearman rho.

The plan named average ranks as the recount's own reading. The first run under the reviewed
convention still used them and failed on these two rows. The rank function was read after that,
and the ordinal rule adopted under the issue's rule for unstated steps. No tolerance changed.

## Values

All rows are in `checks.csv`. Counts and exact values:

| Text | T103 rho (cells) | Recount rho (cells) |
|---|---:|---:|
| Latin words | +0.09 (193) | +0.089 (193) |
| Latin re-cut at random | +0.99 (266) | +0.985 (262.7), 40 seeds; seed 1: +0.986 (266) |
| Latin syllables | +0.14 (252) | +0.136 (252) |
| Latin 4-letter blocks | +0.99 (289) | +0.986 (289) |

Voynich A and B use the loader as logged, which deletes letters inside braces. It gives 11,232 and
23,039 units, as T097's report does. The committed reader keeps them:

| Text | As logged: rho (cells, units) | Committed: rho (cells, units) |
|---|---|---|
| Voynich A | +0.459 (73, 11,232) | +0.453 (72, 11,194), prints +0.45, not +0.46 |
| Voynich B | +0.622 (72, 23,039) | +0.616 (72, 22,996), prints +0.62 |

R from F100's notes column (not deciding): 0.084, 0.139 and 0.994 for Voynich A, Voynich B and
re-cut Latin, against 0.08, 0.14 and 0.98. All within tolerance.

## Blind first pass

`blind.json` was committed before any reviewed code was opened. It does not reproduce the report:

| Text | T103 | Blind |
|---|---:|---:|
| Latin words | +0.09 (193) | +0.098 (186) |
| Latin re-cut | +0.99 (266) | +0.988 (285.4) |
| Latin syllables | +0.14 (252) | +0.272 (212) |
| Latin blocks | +0.99 (289) | +0.988 (319) |
| Voynich A | +0.46 | +0.788 (30) |
| Voynich B | +0.62 | +0.680 (45) |

The main cause is the cell rule. The code keeps cells that occur across a space and have an
across-word expected count of 20 or more. The blind pass also required 20 within words.

## Exploratory, tried after seeing results

Spearman with ties broken in 200 random orders, not part of the verdict:

| Text | Min | Mean | Max |
|---|---:|---:|---:|
| Latin words | +0.086 | +0.094 | +0.099 |
| Latin syllables | +0.189 | +0.237 | +0.290 |
| Voynich A | +0.448 | +0.470 | +0.492 |
| Voynich B | +0.615 | +0.624 | +0.633 |

The code's +0.136 for syllables lies outside the random-order range. First-seen order is not
neutral. T097 (F094) uses the same function; its other rows were not recounted here.

## Unstated steps

`unstated.csv` gives each step, the code's choice, the blind choice and the effect on rho and
cells, one step at a time.

## What ran

From the repository root, Python 3.14 standard library, `nice -n 10`:

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1603_recount.py results/t1603/blind.json` (twice, cmp equal) | 0 |
| `sh scripts/t1603_run.sh <scratch>` | 0 |

`run.log` has the run script's steps: two runs compared, hash seeds 0 to 4 compared, and a rerun of
the blind pass. All outputs are byte-identical, so there is no hash-seed spread.

The reviewed convention is rewritten in `scripts/t1603_reviewed.py`; no reviewed script was
imported or run. Data: `dl/bible/Latin.xml` and `dl/ivtff/ZL3b-n.txt`, the latter identical to
the research repository's copy that the original reader opens.

## Text slips

No wrong number or statement found in T103's files. `results/t101_104.md:19-26` does not say that
every text is cut into lines of 8 units (8 syllables or 8 blocks, `scripts/t101_104.py:64`), or
how ties are ranked.
