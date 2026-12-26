# T1839: pair a weak joining step with a stricter chart

Issue #1447. Plan: [plan.md](plan.md).

**Mixed, about the model only.** A joining step at strength .10 on a .90 chart puts edge coupling (.195) and word-pair
MI (.070) in band together on held-out B, and misses one trait, as T1835's cell without the step does. It does not
bring the whole-word share of the link near the manuscript's: 79% against 18%. The plan's "supported" needs that too.
Without the share the rule would say supported. Nothing here reads or decodes the manuscript.

T535's six-table cell, with no joining step, already has both in band on these seeds (.192 and .099) and misses one
trait. So the step brings the four-table scribe into both bands, but does not beat T535 on these two measures or on
B's miss count. In A the chosen cell misses one trait and T535 two.

![Word-pair MI against edge coupling for every fit cell](t1839.svg)

## Deciding values

Held-out B, seeds 700 to 704, medians.

| Check on the chosen cell | Bar | Value | Result |
|---|---|---|---|
| Edge coupling | .169 to .281 | .195 | in |
| Word-pair MI | .061 to .102 | .070 | in |
| Whole-word share of the link | 14% to 23% | 79% | **out** |
| Traits missed | at most T1835's 1 | 1 | met |

The refuted case is not met either: edge coupling and word-pair MI are both in band. So the verdict is mixed.

## Controls

| Control | Bar | Value | Result |
|---|---|---|---|
| 1. B seed 700 at T1836's cell, against T1836 | every value equal | text fields, extra measures and Voynich B equal | pass |
| 2. Junction measure: Latin, Voynich A, Voynich B | +.1018, 27%, 18% | +.1018, 27%, 18% | pass |
| 3. Levers reach the text: obedience at j 0, .05, .20 | rises; four texts differ | 4.1%, 9.0%, 23.2%; differ | pass |
| 4. Reader with a wrong key | under 50% | 10.9% and 11.0% | pass |
| 5. Set order, `PYTHONHASHSEED` 0 to 4 | values equal | equal | pass |
| Cells beside the grid, fit seeds, against T1836 and T1835 | every value equal | 15 of 15 texts | pass |
| Cells beside the grid, held out, against T1836 | every value equal | 30 of 30 texts | pass |
| Chosen cell held out: lowest reader, shared spellings, changed edges | 99% or more, 0, 0 | 99.17%, 0, 0 | pass |
| Second run | byte-identical | 24 files identical | pass |

## What the step adds at the same chart

Fit seeds, B, medians of three, q .90.

| Measure | Voynich B | No step | j .10 |
|---|---:|---:|---:|
| Edge coupling | .225 | .155 (out) | .189 (in) |
| Word-pair MI | .082 | .103 (out) | .076 (in) |
| Traits missed | | 2 | 1 |
| Word types per 10k | 2,307 | 2,748 | 3,140 |
| Whole-word share of the link | 18% | 89% | 77% |

Both deciding values move the way the hypothesis said. The price is word types: the one trait the chosen cell misses on
held-out B is types, 3,140 against 2,307 (+36%), above T1835's cell at 2,791.

The share falls as j rises, but slowly. The lowest in the grid is 60%, at j .20 on the fit seeds. It reaches about 30%
only at T1836's j .5, where edge coupling is more than twice the manuscript's. These runs show no strength of this
chart that gives both.

## The choice

All eight cells are eligible. **Three cells tie on both of the issue's criteria**: j .05, .10 and .15 at q .90 each
miss one trait at the median and sit inside both bands. The plan's second tie-break, the summed distance from the
Voynich values, picked j .10 (.234) over j .15 (.246) and j .05 (.305). The other two were not held out. Every cell at q .80
leaves a band: edge coupling is under .169 at j .05 and .10, and word-pair MI is under .061 at j .15 and .20.

## Held out: seeds 700 to 704

All values are medians of five, except the reader, which is the lowest. The number in brackets is how many seeds miss
the trait. A trait misses when it is more than 25% of the Voynich value away, or more than T535's floor. Drift matches
on yes or no.

In section A, which took no part in the fit, the chosen cell's edge coupling (.117 against .119) and word-pair MI (.060
against .060) sit on the manuscript's values. Its whole-word share there is 62% against 27%.

<!-- held -->
### Section B

Traits carry the number of seeds out of five that miss them.

| Measure | Voynich B | `join` j 0.10, q 0.90 (chosen) | T1836 (`join` j 0.5, q 0.50) | T535 (6 tables, q 0.70) | T1835 (4 tables, q 1.00) |
|---|---:|---:|---:|---:|---:|
| Edge coupling (T448) | 0.225 | 0.195 | 0.496 (5) | 0.192 | 0.197 |
| R | 0.138 | 0.139 | 0.392 (5) | 0.132 | 0.134 |
| Line reset | 0.014 | 0.037 | 0.011 | 0.040 | 0.045 |
| Word-pair MI | 0.082 | 0.070 | 0.023 (5) | 0.099 | 0.107 (4) |
| Near repeats | 29.4% | 32.5% | 26.2% (2) | 27.4% | 29.6% |
| One-edit neighbors | 99.7% | 98.6% | 99.3% | 98.3% | 98.4% |
| Halves MI | 0.259 | 0.278 | 0.243 | 0.288 | 0.305 |
| Vocabulary drift rho | 0.255 | 0.238 | 0.163 (2) | 0.227 | 0.228 |
| Types per 10k | 2,307 | 3,140 (5) | 3,909 (5) | 3,033 (5) | 2,791 (1) |
| MF | 0.814 | 0.697 | 0.711 | 0.690 | 0.696 |
| Word length CV | 0.354 | 0.419 | 0.398 | 0.417 | 0.421 |
| R on last words | 0.615 | 0.500 | 0.498 | 0.592 | 0.490 |
| **Traits missed, median** | | **1** | **5** | **1** | **1** |
| Singletons | 67.9% | 67.2% | 68.5% | 66.3% | 63.6% |
| Split share, whole section | 41.2% | 30.3% | 19.5% | 28.3% | 34.8% |
| h2 (chars) | 1.996 | 2.271 | 2.335 | 2.227 | 2.212 |
| Edge coupling (gates) | 0.250 | 0.246 | 0.590 | 0.239 | 0.266 |
| Whole-word share of the junction (T242) | 18% | 79% | 30% | 74% | 92% |
| Reader, lowest |  | 99.29% | 99.09% | 99.43% | 99.41% |

### Section A

Traits carry the number of seeds out of five that miss them.

| Measure | Voynich A | `join` j 0.10, q 0.90 (chosen) | T1836 (`join` j 0.5, q 0.50) | T535 (6 tables, q 0.70) | T1835 (4 tables, q 1.00) |
|---|---:|---:|---:|---:|---:|
| Edge coupling (T448) | 0.119 | 0.117 | 0.459 (5) | 0.096 | 0.093 (1) |
| R | 0.084 | 0.087 | 0.357 (5) | 0.065 | 0.062 (3) |
| Line reset | 0.005 | 0.043 | 0.015 | 0.067 | 0.080 |
| Word-pair MI | 0.060 | 0.060 | 0.023 (5) | 0.068 (1) | 0.085 (5) |
| Near repeats | 24.9% | 25.1% (1) | 23.4% (1) | 37.0% (3) | 34.5% (4) |
| One-edit neighbors | 99.9% | 99.1% | 99.0% | 98.3% | 98.8% |
| Halves MI | 0.189 | 0.237 (3) | 0.205 | 0.244 (5) | 0.260 (5) |
| Vocabulary drift rho | 0.267 | 0.300 | 0.220 | 0.254 | 0.323 |
| Types per 10k | 2,966 | 3,308 | 4,004 (5) | 3,143 | 2,911 |
| MF | 0.775 | 0.714 | 0.723 | 0.706 | 0.712 |
| Word length CV | 0.390 | 0.417 | 0.395 | 0.417 | 0.419 |
| R on last words | 0.491 | 0.533 | 0.536 | 0.591 (1) | 0.519 |
| **Traits missed, median** | | **1** | **4** | **2** | **4** |
| Singletons | 68.8% | 69.2% | 71.3% | 68.7% | 66.4% |
| Split share, whole section | 33.2% | 16.5% | 11.7% | 16.6% | 21.0% |
| h2 (chars) | 2.143 | 2.217 | 2.299 | 2.199 | 2.165 |
| Edge coupling (gates) | 0.138 | 0.150 | 0.567 | 0.127 | 0.122 |
| Whole-word share of the junction (T242) | 27% | 62% | 25% | 63% | 82% |
| Reader, lowest |  | 99.17% | 99.10% | 99.31% | 99.21% |
<!-- end held -->

## Fit grid: seeds 690 to 692, B

Medians of three, except the reader, which is the lowest. Rows marked "no step", T535, T1835 and T1836 are beside the
grid and could not be chosen.

<!-- grid -->
| Cell | Eligible | Misses | Traits missed (seeds of 3) | Types per 10k | Split | Singletons | h2 | Edge | Edge (gates) | R | Word-pair MI | Near repeats | Whole-word share | Reader, lowest | Outside band |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `join` j 0.05, q 0.80 | yes | 3 | R 2, edge 3, types 3 | 3,039 | 27.9% | 67.1% | 2.282 | 0.140 | 0.175 | 0.103 | 0.074 | 32.5% | 80% | 99.43% | 0.127 |
| `join` j 0.05, q 0.90 | yes | 1 | edge 1, types 3 | 3,002 | 28.7% | 67.0% | 2.290 | 0.170 | 0.216 | 0.127 | 0.087 | 26.9% | 84% | 99.48% | 0.000 |
| `join` j 0.10, q 0.80 | yes | 2 | edge 3, types 3 | 3,165 | 27.6% | 67.8% | 2.306 | 0.162 | 0.201 | 0.120 | 0.066 | 30.0% | 72% | 99.43% | 0.030 |
| `join` j 0.10, q 0.90 ◀ | yes | 1 | types 3 | 3,140 | 28.2% | 67.5% | 2.314 | 0.189 | 0.240 | 0.141 | 0.076 | 30.7% | 77% | 99.36% | 0.000 |
| `join` j 0.15, q 0.80 | yes | 2 | types 3, wordmi 3 | 3,288 | 25.5% | 68.0% | 2.331 | 0.193 | 0.237 | 0.145 | 0.057 | 27.8% | 70% | 99.42% | 0.048 |
| `join` j 0.15, q 0.90 | yes | 1 | R 1, types 3 | 3,269 | 26.0% | 67.8% | 2.333 | 0.214 | 0.268 | 0.161 | 0.066 | 31.2% | 66% | 99.39% | 0.000 |
| `join` j 0.20, q 0.80 | yes | 3 | R 3, types 3, wordmi 3 | 3,426 | 23.6% | 68.3% | 2.341 | 0.228 | 0.277 | 0.176 | 0.051 | 32.5% | 60% | 99.39% | 0.128 |
| `join` j 0.20, q 0.90 | yes | 3 | R 3, types 3, wordmi 2 | 3,424 | 24.4% | 68.1% | 2.351 | 0.255 | 0.316 | 0.195 | 0.058 | 28.8% | 62% | 99.46% | 0.040 |
| T1836 (`join` j 0.5, q 0.50) |  | 4 | R 3, edge 3, near 1, types 3, wordmi 3 | 3,827 | 18.8% | 69.3% | 2.372 | 0.496 | 0.591 | 0.403 | 0.022 | 27.5% | 28% | 99.26% | 1.438 |
| no step, q 0.80 |  | 2 | R 3, edge 3, near 1 | 2,757 | 33.7% | 65.4% | 2.251 | 0.124 | 0.158 | 0.090 | 0.090 | 35.7% | 91% | 99.41% | 0.201 |
| no step, q 0.90 |  | 2 | edge 3, near 1, wordmi 3 | 2,748 | 31.0% | 65.2% | 2.259 | 0.155 | 0.200 | 0.113 | 0.103 | 31.1% | 89% | 99.44% | 0.077 |
| T1835 (4 tables, q 1.00) |  | 1 | wordmi 3 | 2,760 | 31.8% | 65.1% | 2.262 | 0.203 | 0.264 | 0.146 | 0.112 | 30.9% | 96% | 99.59% | 0.119 |
| T535 (6 tables, q 0.70) |  | 1 | types 3 | 3,087 | 27.1% | 66.3% | 2.223 | 0.194 | 0.242 | 0.131 | 0.095 | 29.0% | 71% | 99.30% | 0.000 |
<!-- end grid -->

## What the plan got wrong

No bar, rule or reading changed after a value was seen.

- **Wording of the step.** The plan says "each written word after a line's first glyph". It means each word after a
  line's first word. The code is T1836's, unchanged.
- **The share's band.** The plan called it its weakest choice, and it decides between mixed and supported. Under the
  other reading, where "near the manuscript's" is described and not judged, the verdict is supported. The width of the
  band does not matter much: no band that could be called near 18% takes in 79%.

## Commands

Run from the worktree root. WORK is a folder outside the repository. Python 3.14, up to two processes at `nice -n 10`.

| Command | Exit | Output |
|---|---:|---|
| `sh scripts/t1839_run.sh WORK results/t1839 control` | 0 | [control.json](control.json) |
| `sh scripts/t1839_run.sh WORK results/t1839 hashseeds` | 0 | [hashseeds.json](hashseeds.json) |
| `sh scripts/t1839_run.sh WORK results/t1839 fit` | 0 | [fit.json](fit.json) |
| `sh scripts/t1839_run.sh WORK results/t1839 heldout` | 0 | [heldout.json](heldout.json), [texts](texts) |
| `sh scripts/t1839_rerun.sh WORK/rerun` | 0 | all four stages again, 24 files identical |
| `python3.14 -B scripts/t1839_report.py` | 0 | the held-out tables, the fit grid and `t1839.svg` |
