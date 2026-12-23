# T1228: replay of T773 (issue #831)

**supported.** Every number in `results/t773` and in F866 reproduces. The full scope was replayed, with no subset. 36 of 47 output files are byte-identical; the other 11 differ only in file paths or the graph's host footnote.

## Files that are not byte-identical

| File | What differs |
|---|---|
| `fixture_--mutate=` d1flip, gateb, linecls, lowgate, nodmatch, plantall, plantflat `.log` (7 files) | script path in the traceback lines |
| `amend1/gate_ZL3b.log`, `amend1/gate_ZL3b_--inner.log`, `amend1/gate_IT2a_--inner.log` | script path and name in the RuntimeWarning line |
| `t773.svg` | footnote host: `Apple M5 Pro, 48 GB, macOS 27.2.1` logged, `Apple M5, 32 GB, macOS 27.0.1` replayed |

The home folder in the replayed logs was rewritten to `~` before commit. The path differences were checked by normalizing both paths to one token, after which all 10 logs match.

## Compared numbers

Replayed values are read from `results/t1228/replay`.

| Number | Logged | Replayed | Match |
|---|---|---|:---:|
| F866 ZL3b B d1 (above - two) | +.26, -.01 to +.46 | +0.264, -0.010 to +0.458 | yes |
| F866 ZL3b B d2 (above - same) | .00, -.13 to +.10 | -0.004, -0.128 to +0.095 | yes |
| F866 gates (a), (b) ZL3b B | 17, 17 | 17, 17 | yes |
| F866 gates (a), (b) IT2a B | 16, 18 | 16, 18 | yes |
| F866 aligned excess d3, ZL3b B | +.23 (+.10 to +.37) | +0.233 (+0.103 to +0.367) | yes |
| F866 calls B / IT2a B / ZL3b A / IT2a A | distance / distance / mixed / untestable | same | yes |
| README O/E ZL3b B same, above, two above | 1.225, 1.195, 0.926 | 1.225, 1.195, 0.926 | yes |
| README IT2a B d1 | +0.171 [-0.133, +0.423] | +0.171 [-0.133, +0.423] | yes |
| README IT2a B d2 | +0.029 [-0.142, +0.171] | +0.029 [-0.142, +0.171] | yes |
| README ZL3b A d1, d2 | +0.325 [+0.116, +0.499], +0.085 [-0.004, +0.232] | same | yes |
| README line plant mean d1, ZL3b B | +0.304 | +0.304 | yes |
| README two-above pairs at D 7-8, 9-10, 11-12 | 271, 841, 2,320 | 271, 841, 2,320 | yes |
| README aligned against unaligned, ZL3b B | 1.304, 1.181 | 1.304, 1.181 | yes |
| README aligned IT2a B | 1.308, 1.182, +0.274 [+0.083, +0.434] | same | yes |
| README aligned d3, ZL3b A and IT2a A | -0.073, -0.060 | -0.073, -0.060 | yes |
| README inner gate (a): ZL3b A, ZL3b B, IT2a B, IT2a A | 19, 7, 13, 11 | 19, 7, 13, 11 | yes |
| README inner ZL3b A d1 | +0.378 [+0.246, +0.515] | +0.378 [+0.246, +0.515] | yes |
| amend1 all-class O/E same, above, two above | 1.43, 1.31, 1.22 | 1.427, 1.305, 1.219 | yes |
| amend1 mean d2; gates ZL3b B | -0.10; 15, 12 | -0.096; 15, 12 | yes |
| amend2 all-class O/E same, above, two above; mean d1 | 1.33, 1.31, 1.24; +0.10 | 1.326, 1.315, 1.239; +0.096 | yes |
| amend2 gate (a) ZL3b B | 15 | 15 | yes |
| 7 fixture mutants | all fail | all exit 1, same errors | yes |
| `count*.json`, `gate_*.json`, `score_*.json`, `tables.md` | - | byte-identical | yes |

## Disagreements with the text

Neither is in F866 or changes a call. Neither is a rounding slip.

1. `results/t773/plan.md:49` gives the two-above expected reuse rate in ZL3b B as "5.2% against 4.0%". `count.json` gives 5.30% for two above, 3.90% same line, 4.20% line above, 4.12% over all pairs. 5.21% and 4.06% are the IT2a B values.
2. `results/t773/README.md:5` says "Two above exists only at D >= 7", and `plan.md:37` says the same. ZL3b B has 34 two-above pairs at D 5-6 (`plan.md:32`, `count.json`), and IT2a B has 1 at D 3-4 and 32 at D 5-6. These bins are under the 100-pair floor, so "d1 rests on three D bins" is right.

## Commands

`bash scripts/t1228_run.sh` under `gtimeout 5400`, exit 0, 21:30:18 to 21:37:00, one process at a time. Python 3.14.7, numpy 2.5.5, PYTHONHASHSEED=0. No solver. The arguments are listed in `plan.md`.

| Step | Exit |
|---|---:|
| fixture | 0 |
| fixture_--mutate=lowgate | 1 |
| fixture_--mutate=nodmatch | 1 |
| fixture_--mutate=linecls | 1 |
| fixture_--mutate=d1flip | 1 |
| fixture_--mutate=plantall | 1 |
| fixture_--mutate=gateb | 1 |
| fixture_--mutate=plantflat | 1 |
| count | 0 |
| count_--inner | 0 |
| gate_ZL3b | 0 |
| gate_ZL3b_--inner | 0 |
| gate_IT2a | 0 |
| gate_IT2a_--inner | 0 |
| score_ZL3b | 0 |
| score_ZL3b_--inner | 0 |
| score_IT2a | 0 |
| score_IT2a_--inner | 0 |
| report | 0 |
| graph | 0 |
| amend (run 1) gate_ZL3b | 0 |
| amend (run 1) gate_ZL3b_--inner | 0 |
| amend (run 1) gate_IT2a | 0 |
| amend (run 1) gate_IT2a_--inner | 0 |
| amend (run 2) gate_ZL3b | 0 |
| amend (run 2) gate_ZL3b_--inner | 0 |
| amend (run 2) gate_IT2a | 0 |
| amend (run 2) gate_IT2a_--inner | 0 |

The 8 rows marked amend are the `amend1/` (run 1) and `amend2/` (run 2) gate runs.

`python3 -I scripts/t1228_compare.py`, exit 0, prints the table below.

## Copies

- `scripts/t1228_t773_graph.py`: `t773_graph.py` with the output folder changed to `results/t1228/replay`.
- `scripts/t1228_distance_d3131920.py`, `scripts/t1228_distance_2e587a17.py`: `t773_distance.py` as committed at those hashes, for `amend1/` and `amend2/`.

## File comparison

| File | Bytes | Values compared | Differ |
|---|---|---:|---:|
| amend1/gate_IT2a.json | identical | 879 | 0 |
| amend1/gate_IT2a.log | identical | 47 | 0 |
| amend1/gate_IT2a_--inner.log | differs | 47 | 48 |
| amend1/gate_IT2a_inner.json | identical | 877 | 0 |
| amend1/gate_ZL3b.json | identical | 879 | 0 |
| amend1/gate_ZL3b.log | differs | 49 | 50 |
| amend1/gate_ZL3b_--inner.log | differs | 48 | 50 |
| amend1/gate_ZL3b_inner.json | identical | 878 | 0 |
| amend2/gate_IT2a.json | identical | 879 | 0 |
| amend2/gate_IT2a.log | identical | 47 | 0 |
| amend2/gate_IT2a_--inner.log | identical | 45 | 0 |
| amend2/gate_IT2a_inner.json | identical | 877 | 0 |
| amend2/gate_ZL3b.json | identical | 879 | 0 |
| amend2/gate_ZL3b.log | identical | 47 | 0 |
| amend2/gate_ZL3b_--inner.log | identical | 46 | 0 |
| amend2/gate_ZL3b_inner.json | identical | 878 | 0 |
| count.json | identical | 170 | 0 |
| count.log | identical | 110 | 0 |
| count_--inner.log | identical | 107 | 0 |
| count_inner.json | identical | 167 | 0 |
| fixture.log | identical | 0 | 0 |
| fixture_--mutate=d1flip.log | differs | 12 | 14 |
| fixture_--mutate=gateb.log | differs | 4 | 6 |
| fixture_--mutate=linecls.log | differs | 6 | 8 |
| fixture_--mutate=lowgate.log | differs | 4 | 6 |
| fixture_--mutate=nodmatch.log | differs | 4 | 6 |
| fixture_--mutate=plantall.log | differs | 10 | 10 |
| fixture_--mutate=plantflat.log | differs | 10 | 10 |
| gate_IT2a.json | identical | 879 | 0 |
| gate_IT2a.log | identical | 47 | 0 |
| gate_IT2a_--inner.log | identical | 45 | 0 |
| gate_IT2a_inner.json | identical | 877 | 0 |
| gate_ZL3b.json | identical | 879 | 0 |
| gate_ZL3b.log | identical | 47 | 0 |
| gate_ZL3b_--inner.log | identical | 46 | 0 |
| gate_ZL3b_inner.json | identical | 878 | 0 |
| report.log | identical | 1129 | 0 |
| score_IT2a.json | identical | 244 | 0 |
| score_IT2a.log | identical | 2 | 0 |
| score_IT2a_--inner.log | identical | 2 | 0 |
| score_IT2a_inner.json | identical | 242 | 0 |
| score_ZL3b.json | identical | 244 | 0 |
| score_ZL3b.log | identical | 2 | 0 |
| score_ZL3b_--inner.log | identical | 2 | 0 |
| score_ZL3b_inner.json | identical | 243 | 0 |
| t773.svg | differs | 849 | 2 |
| tables.md | identical | 1129 | 0 |

36 of 47 files identical; 15792 values compared.
