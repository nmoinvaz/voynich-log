# T1760: does a scribe pick a word's abbreviated or full form by how the previous word ended?

**Verdict: mixed.** The medieval scribes abbreviate slightly more often after a word that ends in a
vowel. The pooled log odds ratio is +0.095 (odds ratio 1.10), `p` = .029. That misses the .01 bar for
supported and is under the .05 bar for refuted. The test had the power it asked for: a planted ratio of
.3 is found in 1,000 of 1,000 copies. Rule and choices: [plan.md](plan.md).

![Log odds ratio after a vowel against after a consonant, pooled, by reading and per manuscript](t1760.svg)

## Deciding values

11 manuscripts, 81,939 units. 11,637 units, in 2,042 cells, have both forms and both classes in their
cell and so bear on the statistic. 2 units were left out because the previous word could not be read.

| Value | Result | Bar | Outcome |
|---|---:|---:|---|
| Size check, no effect, copies with `p` below .01 | 10 of 1,000 | at most 20 | passed |
| Power forecast, planted log odds ratio .3 | 1,000 of 1,000 | at least 970 | passed |
| Positive control | 20 of 20 | at least 18 | passed |
| Pooled `p` | .029 | below .01 supported, above .05 refuted | **mixed** |

| Deciding statistic | Value |
|---|---:|
| Mantel-Haenszel log odds ratio | +0.095 |
| Null, 95th percentile of the absolute value | 0.085 |
| Null, 99th percentile of the absolute value | 0.111 |
| Abbreviated after a vowel, observed | 2,745 |
| Abbreviated after a vowel, expected | 2,695.2 |

The control's planted copies gave ratios from .212 to .384.

## The class rule matters

The rule counts a previous word that ends in an abbreviation mark as a consonant. Those words do not
behave like the other consonant-ending words. They lean the same way as vowel-ending ones, so the rule
narrows the contrast.

| Previous word ends in | `z` of the abbreviated count |
|---|---:|
| a vowel | +2.18 |
| an abbreviation mark | +1.96 |
| another consonant | -3.92 |

| Reading | Log odds ratio | `p` | Under the decision bars |
|---|---:|---:|---|
| Mark as consonant (the rule, decides) | +0.095 | .029 | mixed |
| Mark-ending words left out | +0.160 | .0024 | below .01 |
| Three classes, chi-square | none | .0003 | below .01 |
| Previous word read as expanded | +0.126 | .0030 | below .01 |

The rule was fixed before the run, so the verdict stays mixed. These three readings were planned as not
deciding and share their data, so they are not three separate confirmations. They are grounds for a new
test on text not yet read, with its bar fixed first.

A mark-ending word is also an abbreviated word. Its lean may be a scribe abbreviating two words running,
and this test cannot separate the two.

## Other readings, not deciding

| Reading | Units | Informative cells | Log odds ratio | `p` |
|---|---:|---:|---:|---:|
| All 11 (decides) | 81,939 | 2,042 | +0.095 | .029 |
| Without H1 | 56,160 | 1,497 | +0.107 | .038 |
| Middle Dutch | 80,984 | 2,013 | +0.101 | .021 |
| German | 955 | 29 | -0.440 | .276 |
| Mid-line words only | 72,316 | 1,695 | +0.098 | .039 |
| Line-final words only | 9,623 | 347 | +0.076 | .471 |
| Lines of 4 or more words | 81,429 | 2,014 | +0.089 | .046 |
| Final `ij` read as a vowel | 81,939 | 2,045 | +0.092 | .040 |

| ID | Units | Informative cells | Log odds ratio | Null 95th percentile | `p` |
|---|---:|---:|---:|---:|---:|
| H1 | 25,779 | 545 | +0.060 | 0.167 | .471 |
| H12 | 19,469 | 379 | -0.047 | 0.205 | .677 |
| H13 | 10,716 | 323 | +0.242 | 0.219 | .030 |
| H11 | 7,933 | 264 | +0.200 | 0.220 | .076 |
| H5 | 5,631 | 219 | -0.021 | 0.259 | .892 |
| H7 | 4,961 | 25 | +0.070 | 0.861 | .992 |
| H4 | 4,158 | 183 | +0.129 | 0.290 | .385 |
| H3 | 1,270 | 41 | +0.349 | 0.677 | .306 |
| H9 | 1,067 | 34 | +0.562 | 0.753 | .145 |
| D1 | 710 | 7 | -infinity | infinite | .130 |
| D4 | 245 | 22 | -0.181 | 0.907 | .776 |

* **The last letter in full.** Chi-square 24.5 over 19 letter groups, `p` = .176. The largest departures
  are less abbreviation after `n` (`z` = -2.32) and more after a mark (+1.96).
* **The previous word's type held.** Observed minus expected is +49.8 units, against a 95th percentile
  of 49.7 for the absolute value (`p` = .0499). So the lean is only just beyond what an equally large set
  of previous words picked at random would give.
* **Repeated phrases alone.** With a random lean of SD .6 log-odds for each pair of twin and previous
  word, 1 of 200 copies has `p` below .01. About 2 are expected with no lean.

## What this says for the junction

Neither answer. These scribes do not clearly choose the form by how the previous word ended, and the
result does not rule it out. The deciding lean is small: about 50 more abbreviations after a vowel than
chance, in 11,637 units that could show it. It gives no settled ordinary-scribe counterpart of the
entry-side junction (T437).

## Limits

* Most cells cannot bear on the statistic: 11,637 of 81,939 units do.
* The previous-word-type and repeated-phrase readings were run on the deciding two classes only.
* The size check draws from the null's own model. It checks the code and cannot catch a dependence the
  model leaves out.
* Most Herne pages are machine readings, and the Herne expansions are not hand-checked.
* Latin scribes are not tested.
* Line-first tokens are left out, so nothing is said about a choice made across the line break.
* `score.json` and `sides.json` keep T1758's key name `abbreviated_before_vowel`. Here it holds the count
  after a vowel.
* D1's ratio and D1's null percentiles are infinite. `sides.json` writes them as `Infinity`, which strict
  JSON parsers reject.

No step of the plan failed. The one choice that turned out to matter is the mark rule, given both ways
above.

## Commands

Python 3.14, standard library, `nice -n 10`, one process.

| Command | Exit |
|---|---:|
| `python3.14 -B -s scripts/t1760.py check` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1760_run.sh counts <dl> results/t1760` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1760_run.sh size <dl> results/t1760` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1760_run.sh forecast <dl> results/t1760` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1760_run.sh control <dl> results/t1760` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1760_run.sh score <dl> results/t1760` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1760_run.sh sides <dl> results/t1760` | 0 |
| `sh scripts/t1760_repeat.sh <dl> <scratch>` | 0 |
| `python3.14 -B -s scripts/t1760_plot.py` | 0 |

The repeat ran all six steps under `PYTHONHASHSEED=1`. Every output is byte-identical to the committed
one.
