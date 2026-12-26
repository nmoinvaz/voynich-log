# T1834: fewer tables and more joined words

Issue #1442. Plan: [plan.md](plan.md).

**No verdict: this is a build task.** The choice rule picks T535's own cell, 6 tables and f .08, so fewer tables and more
joined words give no better scribe under it. No cell holds word types, split share and edge coupling together.

![Word types and split share over the fit grid](t1834.svg)

## Deciding values

| Check | Bar | Value | Result |
|---|---|---|---|
| Control 1: B 610 lines and layout | byte-identical to `results/t535` | identical | pass |
| Control 1: 16 text fields and 6 Voynich B fields, old distance sum | equal | equal | pass |
| Control 2: reader with a wrong key | under 50% | 10.5% | pass |
| Control 3: text and values, `PYTHONHASHSEED` 1 to 4 | equal to seed 0 | equal | pass |
| Eligibility: reader, shared spellings, changed edges | 99% or more, 0, 0 | all 12 cells pass | pass |
| Held-out texts: lowest reader, shared spellings, changed edges | 99% or more, 0, 0 | 99.31%, 0, 0 | pass |
| Second run | byte-identical | 24 files identical | pass |

## The choice

Three cells tie at a median of 1 miss on seeds 690 to 692. The first tie, distance outside band of types and split share,
decides:

| Cell | Misses | Outside band | Trait missed |
|---|---:|---:|---|
| 6 tables, f .08 | 1 | .180 | types |
| 5 tables, f .04 | 1 | .185 | word-pair MI |
| 6 tables, f .04 | 1 | .243 | word-pair MI |

The margin over 5 tables, f .04 is .005 on three seeds. Other fit seeds could pick either. The eligibility filter removes
no cell, so it does not change the pick.

## What the levers do

Fit seeds, B. Voynich B has 2,307 types and a 41.2% split share. Types are in band up to 2,884, split share from 30.9%.

| Cells | Types in band | Split share in band | Edge coupling |
|---|---|---|---|
| 4 tables, f .04 | yes | no | halved |
| 4 tables, f .08 | yes, 2,714 | yes, 34.2% | halved, .127 |
| 4 tables, f .12 and .16 | no | yes | halved |
| 5 or 6 tables, f .04 | yes | no | kept |
| 5 or 6 tables, f .08 and up | no | no | kept |

4 tables, f .08 also has 65.0% singletons against 67.9%. It misses R, edge coupling and near repeats.

## Held out: seeds 700 to 704

The chosen cell is T535's, so one cell ran. A trait misses when it is more than 25% of the Voynich value away, or more
than T535's floor. Drift matches on yes or no: rho at least .1 and p under .01. Values are medians of five, except the
reader, which is the lowest. T535's committed seeds are beside them.

<!-- held -->
### Section B

| Measure | Voynich B | Seeds 700-704 | Seeds missing | T535 committed, 610-614 |
|---|---:|---:|---:|---:|
| Edge coupling (T448) | 0.225 | 0.192 | 0/5 | 0.191 |
| R | 0.138 | 0.132 | 0/5 | 0.132 |
| Line reset | 0.014 | 0.040 | 0/5 | 0.045 |
| Word-pair MI | 0.082 | 0.099 | 0/5 | 0.100 |
| Near repeats | 29.4% | 27.4% | 0/5 | 27.2% |
| One-edit neighbors | 99.7% | 98.3% | 0/5 | 98.2% |
| Halves MI | 0.259 | 0.288 | 0/5 | 0.290 |
| Vocabulary drift rho | 0.255 | 0.227 | 0/5 | 0.291 |
| Types per 10k | 2,307 | 3,033 | 5/5 | 3,038 |
| MF | 0.814 | 0.690 | 0/5 | 0.693 |
| Word length CV | 0.354 | 0.417 | 0/5 | 0.417 |
| R on last words | 0.615 | 0.592 | 0/5 | 0.590 |
| **Traits missed, median** | | **1** | | **1** |
| Singletons | 67.9% | 66.3% | | 65.9% |
| Split share, whole section | 41.2% | 28.3% | | 26.3% |
| h2 (chars) | 1.996 | 2.227 | | 2.246 |
| Edge coupling (gates) | 0.250 | 0.239 | | 0.244 |
| Reader, lowest |  | 99.43% | | 99.30% |

Missed per seed: 700 types; 701 types; 702 types; 703 types; 704 types.

### Section A

| Measure | Voynich A | Seeds 700-704 | Seeds missing | T535 committed, 610-614 |
|---|---:|---:|---:|---:|
| Edge coupling (T448) | 0.119 | 0.096 | 0/5 | 0.096 |
| R | 0.084 | 0.065 | 0/5 | 0.066 |
| Line reset | 0.005 | 0.067 | 0/5 | 0.043 |
| Word-pair MI | 0.060 | 0.068 | 1/5 | 0.063 |
| Near repeats | 24.9% | 37.0% | 3/5 | 37.3% |
| One-edit neighbors | 99.9% | 98.3% | 0/5 | 98.7% |
| Halves MI | 0.189 | 0.244 | 5/5 | 0.244 |
| Vocabulary drift rho | 0.267 | 0.254 | 0/5 | 0.230 |
| Types per 10k | 2,966 | 3,143 | 0/5 | 3,276 |
| MF | 0.775 | 0.706 | 0/5 | 0.706 |
| Word length CV | 0.390 | 0.417 | 0/5 | 0.419 |
| R on last words | 0.491 | 0.591 | 1/5 | 0.600 |
| **Traits missed, median** | | **2** | | **2** |
| Singletons | 68.8% | 68.7% | | 68.7% |
| Split share, whole section | 33.2% | 16.6% | | 16.2% |
| h2 (chars) | 2.143 | 2.199 | | 2.211 |
| Edge coupling (gates) | 0.138 | 0.127 | | 0.125 |
| Reader, lowest |  | 99.31% | | 99.26% |

Missed per seed: 700 near, halves, Rlast; 701 near, halves; 702 wordmi, halves; 703 near, halves; 704 halves.
<!-- end held -->

## Full fit grid

Medians of seeds 690 to 692 in B. Outside band is the first tie's distance. ◀ marks the chosen cell.

<!-- grid -->
| n | f | Misses | Traits missed (seeds of 3) | Types per 10k | Split | Singletons | h2 | Edge | R | Word-pair MI | Reader, lowest | Outside band |
|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 0.04 | 3 | R 3, edge 3, halves 2, near 1 | 2,418 | 29.7% | 58.1% | 2.215 | 0.121 | 0.071 | 0.094 | 99.48% | 0.030 |
| 4 | 0.08 | 3 | R 3, edge 3, near 2 | 2,714 | 34.2% | 65.0% | 2.248 | 0.127 | 0.073 | 0.084 | 99.47% | 0.000 |
| 4 | 0.12 | 4 | CV 3, R 3, edge 3, types 3 | 3,056 | 33.7% | 70.0% | 2.276 | 0.118 | 0.070 | 0.067 | 99.43% | 0.075 |
| 4 | 0.16 | 6 | CV 3, R 3, edge 3, near 2, types 3, wordmi 2 | 3,407 | 33.7% | 73.8% | 2.298 | 0.119 | 0.069 | 0.057 | 99.38% | 0.227 |
| 5 | 0.04 | 1 | near 1, wordmi 2 | 2,780 | 23.3% | 59.1% | 2.167 | 0.248 | 0.131 | 0.119 | 99.38% | 0.185 |
| 5 | 0.08 | 2 | drift 1, near 2, types 3, wordmi 2 | 3,056 | 27.0% | 65.3% | 2.208 | 0.244 | 0.130 | 0.103 | 99.42% | 0.169 |
| 5 | 0.12 | 3 | CV 3, drift 1, near 2, types 3, wordmi 1 | 3,354 | 29.8% | 69.9% | 2.230 | 0.242 | 0.129 | 0.086 | 99.39% | 0.230 |
| 5 | 0.16 | 2 | CV 3, near 1, types 3 | 3,735 | 28.2% | 73.0% | 2.256 | 0.243 | 0.130 | 0.077 | 99.41% | 0.435 |
| 6 | 0.04 | 1 | types 1, wordmi 3 | 2,839 | 20.9% | 60.7% | 2.191 | 0.242 | 0.127 | 0.110 | 99.43% | 0.243 |
| 6 | 0.08 ◀ | 1 | types 3 | 3,087 | 27.1% | 66.3% | 2.223 | 0.242 | 0.131 | 0.095 | 99.30% | 0.180 |
| 6 | 0.12 | 2 | CV 3, types 3 | 3,431 | 27.1% | 70.3% | 2.251 | 0.239 | 0.125 | 0.084 | 99.35% | 0.330 |
| 6 | 0.16 | 2 | CV 3, types 3 | 3,753 | 28.1% | 73.6% | 2.275 | 0.235 | 0.126 | 0.067 | 99.27% | 0.444 |
<!-- end grid -->

## What the plan got wrong

**Control 1 failed as first written** (commit d4b56558). It asked for T535's committed values under current code. Drift
rho was .062269 against .062235 on the text, and .254571 against .254535 on Voynich B. Every other value and both files
were equal.

The cause is commit 7977b73d, "Sum page distances in a fixed order". It changed `js()` in `scripts/t156_161.py` after
T535's values were computed. The coordinator approved an amended control: byte-identical texts, and every value equal
under the old sum. Commit 4a9b9ad7 amends the plan, before any fit or held-out text. Two readings:

- **As first written:** control-failed, and nothing is scored.
- **As amended:** the harness is T535's and the grid is scored. This is the reading taken here.

All scores here use current code. T535's committed column uses the old sum. The two sums differ in drift rho alone, by
under .0001.

**Control 3 compared too little.** It compared text bytes only, which cannot show that a value depends on set order. The
same amendment made it compare the values too.

## Commands

Run from the worktree root. WORK and WORK2 are folders outside the repository. Python 3.14.5, up to two processes at
`nice -n 10`.

| Command | Exit | Output |
|---|---:|---|
| `sh scripts/t1834_run.sh WORK results/t1834 control` | 0 | [control.json](control.json) |
| `sh scripts/t1834_run.sh WORK results/t1834 hashseeds` | 0 | [hashseeds.json](hashseeds.json) |
| `sh scripts/t1834_run.sh WORK results/t1834 fit` | 0 | [fit.json](fit.json) |
| `sh scripts/t1834_run.sh WORK results/t1834 heldout` | 0 | [heldout.json](heldout.json), [texts](texts) |
| `sh scripts/t1834_rerun.sh WORK2` | 0 | all four stages again, compared |
| `python3.14 -B scripts/t1834_report.py` | 0 | the held-out tables, the fit grid and `t1834.svg` |

Before the amendment, `control` exited 1 twice and a diagnosis stage with the old sum exited 0 twice. Both wrote
identical files each time (commit d4b56558).
