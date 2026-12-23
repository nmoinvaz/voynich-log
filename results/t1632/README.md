# T1632: does the vowel after ch and sh vary from page to page more than chance?

**Verdict: supported.** Within section, Currier language and hand, pages differ in the vowel after
ch and sh far more than a random deal of the same units does. In GC2a the chi-square over df is
2.95. None of 10,000 permutations reached it, and the largest was 1.27.

This does not show a change of scribal habit. Units on one page are not independent, so repeated
words or a page's vocabulary raise the same ratio. No two-state switch was fit or tested.

![Pooled ratio against its null and the planted copies](t1632.svg)

## Deciding values (GC2a)

| Value | Result | Bar | Met |
|---|---:|---|---|
| Planted .10 switch, draws with p < .01 | 20 of 20 | at least 18 | yes |
| Permuted copies, draws with p < .01 | 0 of 20 | at most 1 | yes |
| Pages scored | 182 | at least 30 | yes |
| p of the pooled ratio | .0001 (0 of 10,000) | < .01 supported, > .05 refuted | supported |

| Ratio of | chi-square / df |
|---|---:|
| Manuscript (chi-square 1502.3 on 510 df) | 2.946 |
| Permutation null: median, 99th percentile, largest | 1.000, 1.155, 1.271 |
| Planted draws: lowest, highest | 1.229, 1.448 |
| Permuted draws: lowest, highest | 0.851, 1.092 |

The manuscript's ratio is well above every planted copy. The pages vary much more than a .10
switch in the e share would make them.

## ZL3b (exploratory)

| Value | Result | Bar | Met |
|---|---:|---|---|
| Planted draws with p < .01 | 19 of 20 | at least 18 | yes |
| Permuted draws with p < .01 | 0 of 20 | at most 1 | yes |
| Pages scored | 180 | at least 30 | yes |
| Pooled ratio (chi-square 1440.6 on 503 df) | 2.864 | | |
| p | .0001 (0 of 10,000) | | |

## Ratio per stratum (not deciding)

Each p is that stratum's own, from the same permutations, with no correction for 12 tests.

| Section | Language | Hand | GC2a pages | GC2a units | GC2a ratio | GC2a p | ZL3b ratio | ZL3b p |
|---|---|---|---:|---:|---:|---:|---:|---:|
| H | A | 1 | 89 | 3642 | 3.61 | .0001 | 3.52 | .0001 |
| S | B | 3 | 22 | 3404 | 3.46 | .0001 | 3.32 | .0001 |
| B | B | 2 | 19 | 1965 | 1.39 | .033 | 1.44 | .019 |
| P | A | 1 | 16 | 768 | 1.36 | .055 | 1.25 | .12 |
| H | B | 2 | 15 | 530 | 2.16 | .0002 | 1.93 | .0005 |
| H | B | 5 | 5 | 165 | 0.87 | .63 | 1.14 | .31 |
| T | B | 2 | 4 | 494 | 6.01 | .0001 | 5.59 | .0001 |
| A | ? | 4 | 3 | 72 | 1.52 | .13 | 1.26 | .33 |
| H | B | 3 | 3 | 96 | 1.30 | .25 | 1.43 | .20 |
| S | A | 3 | 2 | 240 | 7.00 | .0001 | 5.13 | .0014 |
| C | B | 2 | 2 | 135 | 0.28 | .86 | 0.24 | .90 |
| C | ? | 4 | 2 | 58 | 0.34 | .80 | 0.45 | .75 |

ZL3b page and unit counts differ a little. They are in `score_ZL3b.json`.

## Facing pages and leaf sides (not deciding)

Mean total variation distance between two pages' vowel shares, against pages reshuffled within
their stratum. Lower is more alike.

| File | Pair | Pairs | Distance | Random pages | p |
|---|---|---:|---:|---:|---:|
| GC2a | two sides of a leaf | 72 | .153 | .194 | .0001 |
| GC2a | facing pages | 48 | .166 | .188 | .036 |
| ZL3b | two sides of a leaf | 72 | .155 | .191 | .0001 |
| ZL3b | facing pages | 48 | .165 | .187 | .038 |

## e and o only (not deciding)

T1606 counted only these two vowels. This reading needs 20 units of e or o on a page.

| File | Pages scored | Units | df | Ratio | p |
|---|---:|---:|---:|---:|---:|
| GC2a | 162 | 9,599 | 150 | 3.66 | .0001 |
| ZL3b | 163 | 9,609 | 151 | 3.57 | .0001 |

Both readings give the same verdict.

## Where the task or the plan was wrong

* The issue asks for the vowels e, o, a, y "as T1606 defines them". T1606 defines only e and o.
  The plan took the issue's four as deciding and reports e and o above.
* T1606 counted labels too. The issue says paragraph tokens, so labels are left out here.
* **The plan says no page's vowel counts were written before it was committed. That is false for
  three pages.** `power.json` holds each stratum's pooled mix, and in three strata (S B ?, T A 1,
  T B 5) the pool is a single page. Those three page shares were in the file and were printed
  before the commit. One-page strata have no df, so none of them enters any statistic or control.
  The plant size was the issue's fallback and did not depend on them.
* The runner was first committed as `scripts/t1632.py`, outside the `scripts/t1632_*` pattern. It is
  now `scripts/t1632_score.py`, with the same code. The score run again under the new name gave
  byte-identical files.
* The plan's limitation stands: the statistic cannot separate a habit from repeated words or page
  vocabulary.

## Commands

From the repository root. `DL` is `~/Source/voynich-log/dl`, `<scratch>` any empty folder. Python
runs used `nice -n 10`, at most 2 processes, except the self-test and the graph.

| Command | Commit holding its output | Exit |
|---|---|---:|
| `python3.14 -B -s scripts/t1632_lib.py` (self-test) | | 0 |
| `python3.14 -B -s scripts/t1632_power.py DL results/t1632/power.json` | 103ca72f | 0 |
| `sh scripts/t1632_run.sh pos DL results/t1632 <scratch> 0` | 2487a45e | 0 |
| `sh scripts/t1632_run.sh neg DL results/t1632 <scratch> 0` | a65f9b85 | 0 |
| `sh scripts/t1632_run.sh score DL results/t1632 <scratch> 0` | a4630c89 | 0 |
| `sh scripts/t1632_repeat.sh DL results/t1632 <scratch>` (all three, hash seed 1, `cmp` of 6 files) | this one | 0 |
| `python3.14 -B -s scripts/t1632_graph.py` | ad1b3297 | 0 |

All six JSON files are byte-identical between hash seeds 0 and 1. No value depends on set order.

## Files

* `plan.md`: the rule, committed before any control or score.
* `power.json`: the margin-only check that the control could pass.
* `pos_*.json`, `neg_*.json`: every control draw.
* `score_*.json`: the score, the null histogram, the strata, the page pairs and the e-o reading.
