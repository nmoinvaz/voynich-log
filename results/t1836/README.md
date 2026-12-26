# T1836: an ending table and a joining step for the four-table scribe

Issue #1444. Plan: [plan.md](plan.md).

**Refuted, about the model only.** No stepped cell brings edge coupling and word-pair MI into band together. The chosen
cell, a joining step at strength .5 and q .50, couples word edges at more than twice the Voynich value and keeps under
a third of its word-pair MI. On held-out B it misses five traits at the median, against one for T1835's cell without steps. Nothing
here reads or decodes the manuscript.

![Word-pair MI against edge coupling for every fit cell](t1836.svg)

## Deciding values

Held-out B, seeds 700 to 704, medians.

| Check | Bar | Value | Result |
|---|---|---|---|
| Chosen cell: edge coupling | .169 to .281 | .496 | **out** |
| Chosen cell: word-pair MI | .062 to .102 | .023 | **out** |
| Chosen cell: traits missed | at most T1835's 1 | 5 | **more** |
| Best `end` cell: edge coupling, word-pair MI | both in band | .110, .005 | **out** |
| Best `both` cell: edge coupling, word-pair MI | both in band | 1.564, .001 | **out** |

The rule's refuted case is met: neither the chosen cell nor any arm's best cell has both in band.

## Controls

| Control | Bar | Value | Result |
|---|---|---|---|
| 1. B seed 700, 4 tables, q 1.0, no steps, against T1835 | every value equal | all text fields and Voynich B equal | pass |
| 2. Junction measure: Latin, Voynich A, Voynich B | +.1018, 27%, 18% | +.1018, 27%, 18% | pass |
| 3. Steps reach the text, arm `both` | obedience 100% at j 1; three texts differ | 100% and 100%; differ | pass |
| 4. Reader with a wrong key | under 50% | 10.6% and 11.3% | pass |
| 5. Set order, `PYTHONHASHSEED` 0 to 4 | values equal | equal | pass |
| Cells without steps against T1834 and T1835, fit and held out | every value equal | 26 of 26 texts | pass |
| Held-out texts: lowest reader, shared spellings, changed edges | 99% or more, 0, 0 | 99.09%, 0, 0 | pass |
| Second run | byte-identical | 24 files identical | pass |

Control 3 at j .5: 53% of words take the chart's first glyph and 97% end in an ending glyph. Without steps the two
shares are 4% and 94%.

## The choice

Eight of twelve cells are eligible. The `end` and `both` cells at j .5 read 98.7% to 98.9%, under the 99% bar. The two
`join` cells at j .5 and the two at j 1 each miss four traits. The tie-break, distance outside band, picks j .5 at q .50
(1.44) over q .70 (1.48).

The gap to the rest is not close. Every stepped cell misses at least four traits, and the two cells without steps miss
one each.

## Held out: seeds 700 to 704

In B the chosen cell, against Voynich B and T1835's cell:

| Measure | Voynich B | Chosen | T1835's cell |
|---|---:|---:|---:|
| Edge coupling (T448) | .225 | .496 | .197 |
| Word-pair MI | .082 | .023 | .107 |
| Word types per 10k | 2,307 | 3,909 | 2,791 |
| Split share | 41.2% | 19.5% | 34.8% |
| R | .138 | .392 | .134 |
| h2 | 1.996 | 2.335 | 2.212 |
| Singletons | 67.9% | 68.5% | 63.6% |
| Whole-word share of the junction | 18% | 30% | 92% |

Some values move toward the manuscript. The previous word as a whole now says much less about the next first glyph
beyond what its last glyph says: 30% of Latin's excess, against 92% without the step. See the first point under "What
the plan got wrong" for the measure's direction. Line reset (.011 against .014), halves MI (.243 against .259) and
singletons are also nearer than in T1835's cell.

Word types rise in every arm and word-pair MI falls in every arm. At q .70, T1835's fit cell without steps has 2,714
types and word-pair MI .084; `join` at j .5 has 3,853 and .027. An added glyph writes one spelling in several forms.
This run does not test how much of the fall comes from that.

All values are medians of five, except the reader, which is the lowest. The number in brackets is how many seeds miss
the trait. A trait misses when it is more than 25% of the Voynich value away, or more than T535's floor. Drift matches
on yes or no.

<!-- held -->
### Section B

Traits carry the number of seeds out of five that miss them.

| Measure | Voynich B | `join` j 0.5, q 0.50 (chosen) | `both` j 1, q 0.50 | `end` j 1, q 0.70 | T535 (6 tables, q 0.70) | T1835 (4 tables, q 1.00) |
|---|---:|---:|---:|---:|---:|---:|
| Edge coupling (T448) | 0.225 | 0.496 (5) | 1.564 (5) | 0.110 (5) | 0.192 | 0.197 |
| R | 0.138 | 0.392 (5) | 1.442 (5) | 0.088 (5) | 0.132 | 0.134 |
| Line reset | 0.014 | 0.011 | -0.002 | 0.011 | 0.040 | 0.045 |
| Word-pair MI | 0.082 | 0.023 (5) | 0.001 (5) | 0.005 (5) | 0.099 | 0.107 (4) |
| Near repeats | 29.4% | 26.2% (2) | 10.2% (5) | 11.8% (5) | 27.4% | 29.6% |
| One-edit neighbors | 99.7% | 99.3% | 98.9% | 99.1% | 98.3% | 98.4% |
| Halves MI | 0.259 | 0.243 | 0.136 (5) | 0.207 | 0.288 | 0.305 |
| Vocabulary drift rho | 0.255 | 0.163 (2) | 0.008 (5) | 0.089 (4) | 0.227 | 0.228 |
| Types per 10k | 2,307 | 3,909 (5) | 6,352 (5) | 4,670 (5) | 3,033 (5) | 2,791 (1) |
| MF | 0.814 | 0.711 | 0.465 (5) | 0.461 (5) | 0.690 | 0.696 |
| Word length CV | 0.354 | 0.398 | 0.311 | 0.355 | 0.417 | 0.421 |
| R on last words | 0.615 | 0.498 | 0.001 (5) | 0.000 (5) | 0.592 | 0.490 |
| **Traits missed, median** | | **5** | **9** | **8** | **1** | **1** |
| Singletons | 67.9% | 68.5% | 76.6% | 69.4% | 66.3% | 63.6% |
| Split share, whole section | 41.2% | 19.5% | 0.2% | 0.9% | 28.3% | 34.8% |
| h2 (chars) | 1.996 | 2.335 | 2.547 | 2.468 | 2.227 | 2.212 |
| Edge coupling (gates) | 0.250 | 0.590 | 1.922 | 0.143 | 0.239 | 0.266 |
| Whole-word share of the junction (T242) | 18% | 30% | 0% | 9% | 74% | 92% |
| Reader, lowest |  | 99.09% | 99.27% | 99.32% | 99.43% | 99.41% |

### Section A

Traits carry the number of seeds out of five that miss them.

| Measure | Voynich A | `join` j 0.5, q 0.50 (chosen) | `both` j 1, q 0.50 | `end` j 1, q 0.70 | T535 (6 tables, q 0.70) | T1835 (4 tables, q 1.00) |
|---|---:|---:|---:|---:|---:|---:|
| Edge coupling (T448) | 0.119 | 0.459 (5) | 1.488 (5) | 0.055 (5) | 0.096 | 0.093 (1) |
| R | 0.084 | 0.357 (5) | 1.356 (5) | 0.043 (5) | 0.065 | 0.062 (3) |
| Line reset | 0.005 | 0.015 | -0.003 | -0.000 (1) | 0.067 | 0.080 |
| Word-pair MI | 0.060 | 0.023 (5) | 0.002 (5) | 0.003 (5) | 0.068 (1) | 0.085 (5) |
| Near repeats | 24.9% | 23.4% (1) | 6.3% (5) | 12.4% (4) | 37.0% (3) | 34.5% (4) |
| One-edit neighbors | 99.9% | 99.0% | 98.7% | 99.3% | 98.3% | 98.8% |
| Halves MI | 0.189 | 0.205 | 0.097 (5) | 0.162 | 0.244 (5) | 0.260 (5) |
| Vocabulary drift rho | 0.267 | 0.220 | 0.014 (5) | 0.128 (1) | 0.254 | 0.323 |
| Types per 10k | 2,966 | 4,004 (5) | 6,493 (5) | 4,746 (5) | 3,143 | 2,911 |
| MF | 0.775 | 0.723 | 0.478 (5) | 0.477 (5) | 0.706 | 0.712 |
| Word length CV | 0.390 | 0.395 | 0.308 | 0.352 | 0.417 | 0.419 |
| R on last words | 0.491 | 0.536 | 0.002 (5) | 0.000 (5) | 0.591 (1) | 0.519 |
| **Traits missed, median** | | **4** | **9** | **7** | **2** | **4** |
| Singletons | 68.8% | 71.3% | 80.7% | 73.6% | 68.7% | 66.4% |
| Split share, whole section | 33.2% | 11.7% | 0.1% | 0.5% | 16.6% | 21.0% |
| h2 (chars) | 2.143 | 2.299 | 2.535 | 2.438 | 2.199 | 2.165 |
| Edge coupling (gates) | 0.138 | 0.567 | 1.922 | 0.076 | 0.127 | 0.122 |
| Whole-word share of the junction (T242) | 27% | 25% | 0% | 3% | 63% | 82% |
| Reader, lowest |  | 99.10% | 99.20% | 99.22% | 99.31% | 99.21% |
<!-- end held -->

## Fit grid: seeds 690 to 692, B

Medians of three, except the reader, which is the lowest.

<!-- grid -->
| Cell | Eligible | Misses | Traits missed (seeds of 3) | Types per 10k | Split | Singletons | h2 | Edge | Edge (gates) | R | Word-pair MI | Near repeats | Whole-word share | Reader, lowest | Outside band |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `both` j 0.5, q 0.50 | no | 8 | MF 3, R 3, Rlast 3, drift 1, edge 3, halves 3, near 3, types 3, wordmi 3 | 5,736 | 9.0% | 75.6% | 2.550 | 0.554 | 0.658 | 0.485 | 0.002 | 19.1% | 4% | 98.77% | 1.934 |
| `both` j 0.5, q 0.70 | no | 9 | MF 3, R 3, Rlast 3, drift 2, edge 3, halves 3, near 2, types 3, wordmi 3 | 5,749 | 8.3% | 75.8% | 2.558 | 0.579 | 0.694 | 0.509 | 0.003 | 17.9% | 6% | 98.74% | 2.037 |
| `both` j 1, q 0.50 | yes | 8 | MF 3, R 3, Rlast 3, drift 2, edge 3, halves 3, near 2, types 3, wordmi 3 | 6,271 | 0.2% | 76.4% | 2.577 | 1.561 | 1.921 | 1.492 | 0.002 | 16.8% | 0% | 99.43% | 6.407 |
| `both` j 1, q 0.70 | yes | 9 | MF 3, R 3, Rlast 3, drift 3, edge 3, halves 3, near 3, types 3, wordmi 3 | 6,143 | 0.1% | 76.4% | 2.578 | 1.563 | 1.922 | 1.490 | 0.002 | 5.6% | 0% | 99.53% | 6.414 |
| `end` j 0.5, q 0.50 | no | 6 | MF 3, R 3, Rlast 3, drift 1, edge 3, types 3, wordmi 3 | 4,370 | 17.3% | 70.4% | 2.429 | 0.054 | 0.067 | 0.042 | 0.007 | 27.6% | 20% | 98.79% | 1.169 |
| `end` j 0.5, q 0.70 | no | 6 | MF 3, R 3, Rlast 3, drift 1, edge 3, near 1, types 3, wordmi 3 | 4,452 | 15.7% | 70.9% | 2.446 | 0.108 | 0.136 | 0.085 | 0.008 | 27.9% | 22% | 98.92% | 0.921 |
| `end` j 1, q 0.50 | yes | 7 | MF 3, R 3, Rlast 3, edge 3, near 3, types 3, wordmi 3 | 4,592 | 1.0% | 70.1% | 2.496 | 0.055 | 0.070 | 0.045 | 0.004 | 18.1% | 10% | 99.48% | 1.206 |
| `end` j 1, q 0.70 | yes | 7 | MF 3, R 3, Rlast 3, drift 1, edge 3, near 3, types 3, wordmi 3 | 4,665 | 0.8% | 70.0% | 2.511 | 0.109 | 0.140 | 0.090 | 0.004 | 11.8% | 6% | 99.45% | 0.964 |
| `join` j 0.5, q 0.50 ◀ | yes | 4 | R 3, edge 3, near 1, types 3, wordmi 3 | 3,827 | 18.8% | 69.3% | 2.372 | 0.496 | 0.591 | 0.403 | 0.022 | 27.5% | 28% | 99.26% | 1.438 |
| `join` j 0.5, q 0.70 | yes | 4 | R 3, edge 3, near 1, types 3, wordmi 3 | 3,853 | 19.5% | 68.6% | 2.377 | 0.519 | 0.623 | 0.424 | 0.027 | 24.1% | 33% | 99.29% | 1.477 |
| `join` j 1, q 0.50 | yes | 4 | R 3, edge 3, near 1, types 3, wordmi 3 | 4,008 | 10.6% | 68.9% | 2.325 | 1.334 | 1.666 | 1.182 | 0.046 | 35.2% | 0% | 99.39% | 4.854 |
| `join` j 1, q 0.70 | yes | 4 | R 3, edge 3, near 1, types 3, wordmi 2 | 3,936 | 10.7% | 68.7% | 2.328 | 1.338 | 1.672 | 1.180 | 0.052 | 33.9% | 0% | 99.43% | 4.801 |
| T1835 (4 tables, q 1.00) |  | 1 | wordmi 3 | 2,760 | 31.8% | 65.1% | 2.262 | 0.203 | 0.264 | 0.146 | 0.112 | 30.9% | 96% | 99.59% | 0.119 |
| T535 (6 tables, q 0.70) |  | 1 | types 3 | 3,087 | 27.1% | 66.3% | 2.223 | 0.194 | 0.242 | 0.131 | 0.095 | 29.0% | 71% | 99.30% | 0.000 |
<!-- end grid -->

## What the plan got wrong

No bar, rule or reading changed after a value was seen.

- **The junction measure's name.** The plan and the issue call T242's number the share of the junction carried by glyphs
  rather than whole words. `t242_wordedge.py` measures the reverse: how much the previous whole word predicts the next
  first glyph *beyond* its last glyph, as a share of Latin's. Lower means more glyph to glyph. The tables here say
  "whole-word share". The values are unchanged and no rule uses them.
- **The same measure at j 1.** The joining chart then fixes the next first glyph from the last glyph. T242 keeps only
  cells with two or more first glyphs, so none is left and it returns 0. The 0% of the `join` and `both` cells at j 1
  is an empty measure, not a finding.
- **Step obedience for endings.** 94% of words already end in one of the five ending glyphs without any step, so that
  count says little. The line hashes of control 3 are what show the ending table reaches the text.

## Reading notes

- **The other reading of the rule** (a step overwrites a table glyph) was not run.
  [collisions.txt](collisions.txt) counts why: 138 of 276 codes would share a core with another letter with either end
  overwritten, and 200 with both.
- **Which edge coupling.** The rule uses the T448 trait (Voynich B .225). The `gates.py` value (.250) is in the tables
  beside it: .590 for the chosen cell. Either reading puts it out of band.
- **The charts** were drawn by rule and not tuned. A joining chart with weights could lower edge coupling. It would not
  obviously restore word-pair MI, which is at .023 with half the words joined.

## Commands

Run from the worktree root. WORK is a folder outside the repository. Python 3.14, up to two processes at `nice -n 10`.

| Command | Exit | Output |
|---|---:|---|
| `sh scripts/t1836_run.sh WORK results/t1836 control` | 0 | [control.json](control.json) |
| `sh scripts/t1836_run.sh WORK results/t1836 hashseeds` | 0 | [hashseeds.json](hashseeds.json) |
| `sh scripts/t1836_run.sh WORK results/t1836 fit` | 0 | [fit.json](fit.json) |
| `sh scripts/t1836_run.sh WORK results/t1836 heldout` | 0 | [heldout.json](heldout.json), [texts](texts) |
| `sh scripts/t1836_rerun.sh WORK/rerun` | 0 | all four stages again, 24 files identical |
| `python3.14 -B scripts/t1836_collisions.py REPO BIBLES x DL` | 0 | [collisions.txt](collisions.txt) |
| `python3.14 -B scripts/t1836_report.py` | 0 | the held-out tables, the fit grid and `t1836.svg` |
