# T1758: does a scribe pick a word's abbreviated or full form by how the next word begins?

**Verdict: refuted.** The medieval scribes' choice between the two forms does not differ by whether the
next word starts with a vowel or a consonant. The pooled log odds ratio is -0.061, `p` = .261. The
forecast finds a planted ratio of .3 in 998 of 1,000 copies. Rule and choices: [plan.md](plan.md).

![Log odds ratio before a vowel against before a consonant, pooled and per manuscript](t1758.svg)

## Deciding values

11 manuscripts, 83,644 units. Only 9,106 units, in 1,447 cells, have both forms and both classes in
their cell and so bear on the statistic.

| Value | Result | Bar | Outcome |
|---|---:|---:|---|
| Size check, no effect, copies with `p` below .01 | 4 of 1,000 | at most 20 | passed |
| Power forecast, planted log odds ratio .3 | 998 of 1,000 | at least 970 | passed |
| Positive control | 20 of 20 | at least 18 | passed |
| Pooled `p` | .261 | below .01 supported, above .05 refuted | **refuted** |

| Deciding statistic | Value |
|---|---:|
| Mantel-Haenszel log odds ratio | -0.061 |
| Null, 95th percentile of the absolute value | 0.107 |
| Null, 99th percentile of the absolute value | 0.141 |
| Abbreviated before a vowel, observed | 1,509 |
| Abbreviated before a vowel, expected | 1,529.9 |

The control's planted copies gave ratios from .195 to .372.

## Not deciding

| Reading | Units | Informative cells | Log odds ratio | `p` |
|---|---:|---:|---:|---:|
| All 11 (decides) | 83,644 | 1,447 | -0.061 | .261 |
| Without H1 | 57,299 | 1,095 | -0.077 | .219 |
| Middle Dutch | 82,705 | 1,426 | -0.055 | .316 |
| German | 939 | 21 | -0.658 | .201 |
| Line-first words only | 11,624 | 121 | -0.044 | .836 |
| Mid-line words only | 72,020 | 1,326 | -0.063 | .273 |
| Lines of 4 or more words | 83,098 | 1,416 | -0.072 | .197 |
| Next word read as written | 83,603 | 1,446 | -0.062 | .263 |
| Initial `j` and `v` read as `i` and `u` | 83,644 | 1,501 | -0.081 | .131 |

| ID | Units | Informative cells | Log odds ratio | Null 95th percentile | `p` |
|---|---:|---:|---:|---:|---:|
| H1 | 26,345 | 352 | -0.011 | 0.222 | .952 |
| H12 | 19,919 | 273 | -0.141 | 0.246 | .250 |
| H13 | 11,004 | 260 | -0.037 | 0.250 | .770 |
| H11 | 8,175 | 177 | -0.078 | 0.296 | .605 |
| H5 | 5,615 | 170 | -0.070 | 0.310 | .683 |
| H7 | 5,063 | 18 | -0.322 | 1.075 | .465 |
| H4 | 4,208 | 132 | -0.018 | 0.359 | .868 |
| H3 | 1,299 | 23 | -0.065 | 0.904 | .915 |
| H9 | 1,077 | 21 | +0.362 | 0.968 | .461 |
| D1 | 711 | 9 | -1.180 | infinite | .205 |
| D4 | 228 | 12 | -0.460 | 1.587 | .503 |

* **The first letter in full.** Chi-square 41.5 over 27 letter groups, `p` = .039. The largest departure
  is more abbreviation before `m` (`z` = +3.53). This reading does not decide and is not explained here.
* **The next word's type held.** Observed minus expected is -20.9 units, against a 95th percentile of
  39.1 for the absolute value (`p` = .292).
* **Repeated phrases alone.** With a random lean of SD .6 log-odds for each pair of twin and next-word
  type, 5 of 200 copies have `p` below .01. About 2 are expected with no lean.

## What this says for the junction

On these scribes, the choice of form ignores whether the next word starts with a vowel or a consonant.
This measure gives no ordinary-scribe counterpart of the Voynich junction (T374).

## Limits

* Most cells cannot bear on the statistic: 9,106 of 83,644 units do.
* The size check draws from the null's own model. It checks the code and cannot catch a dependence the
  model leaves out.
* Most Herne pages are machine readings, and the Herne expansions are not hand-checked.
* Latin scribes are not tested.
* Line-final tokens are left out, so nothing is said about a choice made across the line break.
* D1's null percentiles are infinite, because some permutations leave one of the two sums empty.
  `sides.json` writes them as `Infinity`, which strict JSON parsers reject.
* D1's and D4's null bands run past the edges of the graph.

No step of the plan turned out wrong.

## Commands

Python 3.14, standard library, `nice -n 10`, one process.

| Command | Exit |
|---|---:|
| `python3.14 -B -s scripts/t1758.py check` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1758_run.sh counts <dl> results/t1758` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1758_run.sh size <dl> results/t1758` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1758_run.sh forecast <dl> results/t1758` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1758_run.sh control <dl> results/t1758` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1758_run.sh score <dl> results/t1758` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1758_run.sh sides <dl> results/t1758` | 0 |
| `sh scripts/t1758_repeat.sh <dl> <scratch>` | 0 |
| `python3.14 -B -s scripts/t1758_plot.py` | 0 |

The repeat ran all six steps under `PYTHONHASHSEED=1`. Every output is byte-identical to the committed
one.
