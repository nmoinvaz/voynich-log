# T1835: restore edge coupling in a four-table scribe

Issue #1443. Plan: [plan.md](plan.md).

**No verdict: this is a build task. The plan's condition is not met.** A chart followed at q 1.0 restores edge coupling
at 4 tables, and word types and split share stay in band. Word-pair MI leaves its band. On held-out B the scribe still
misses one trait at the median, as T535 does: types is gained and word-pair MI is lost. In A it is worse than T535.

![Edge coupling and word types over chart strictness](t1835.svg)

## Deciding values

| Check | Bar | Value | Result |
|---|---|---|---|
| Control 1: B seed 700 at T535's cell against T1834 | every value equal | all text fields and Voynich B equal | pass |
| Control 2: reader with a wrong key | under 50% | 10.6% and 10.9% | pass |
| Control 3: q 1.0 against q .70, B seed 690 | texts differ | differ | pass |
| Control 4: set order, `PYTHONHASHSEED` 0 to 4 | values equal | equal | pass |
| Eligibility: reader, shared spellings, changed edges | 99% or more, 0, 0 | all 8 cells pass | pass |
| Held-out texts: lowest reader, shared spellings, changed edges | 99% or more, 0, 0 | 99.21%, 0, 0 | pass |
| T535's held-out texts against T1834 | equal | 10 of 10 equal | pass |
| Second run | byte-identical | 24 files identical | pass |
| Condition 1: word types, held-out B | at most 2,884 | 2,791 | met |
| Condition 2: split share | at least 30.9% | 34.8% | met |
| Condition 3: edge coupling (T448) | at least .169 | .197 | met |
| Condition 4: no trait lost | none | word-pair MI: .107, band ends at .102; matches on 1 seed of 5 | **not met** |

## The choice

4 tables at q 1.0 has the fewest median misses on seeds 690 to 692, one. No tie-break is used, and the eligibility
filter removes no cell. The pick sits at the edge of the grid, where q ends.

| 4 tables, fit seeds | q .70 | q .80 | q .90 | q 1.0 | Voynich B |
|---|---:|---:|---:|---:|---:|
| Edge coupling (T448) | .103 | .124 | .155 | .203 | .225 |
| R | .073 | .090 | .113 | .146 | .138 |
| Near repeats | 39.5% | 35.7% | 31.1% | 30.9% | 29.4% |
| Word-pair MI | .084 | .090 | .103 | .112 | .082 |
| Word types per 10k | 2,714 | 2,757 | 2,748 | 2,760 | 2,307 |
| Split share | 34.2% | 33.7% | 31.0% | 31.8% | 41.2% |
| Traits missed, median | 3 | 2 | 2 | 1 | |

At 5 tables the same lever overshoots: coupling goes from .193 to .408, and types stay out of band.

## Held out: seeds 700 to 704

In B the chosen cell is nearer Voynich B than T535 on word types, split share and near repeats. It is farther on
word-pair MI, halves MI, singletons (63.6% against 66.3%, Voynich 67.9%) and R on last words. In A it misses four traits
at the median against T535's two: R, word-pair MI, near repeats and halves MI.

T1834's rule chose T535's own cell, so the two are one column. Values are medians of five, except the reader, which is
the lowest. A trait misses when it is more than 25% of the Voynich value away, or more than T535's floor. Drift matches
on yes or no.

<!-- held -->
### Section B

| Measure | Voynich B | Chosen: 4 tables, q 1.00 | Seeds missing | T535 and T1834: 6 tables, q 0.70 | Seeds missing |
|---|---:|---:|---:|---:|---:|
| Edge coupling (T448) | 0.225 | 0.197 | 0/5 | 0.192 | 0/5 |
| R | 0.138 | 0.134 | 0/5 | 0.132 | 0/5 |
| Line reset | 0.014 | 0.045 | 0/5 | 0.040 | 0/5 |
| Word-pair MI | 0.082 | 0.107 | 4/5 | 0.099 | 0/5 |
| Near repeats | 29.4% | 29.6% | 0/5 | 27.4% | 0/5 |
| One-edit neighbors | 99.7% | 98.4% | 0/5 | 98.3% | 0/5 |
| Halves MI | 0.259 | 0.305 | 0/5 | 0.288 | 0/5 |
| Vocabulary drift rho | 0.255 | 0.228 | 0/5 | 0.227 | 0/5 |
| Types per 10k | 2,307 | 2,791 | 1/5 | 3,033 | 5/5 |
| MF | 0.814 | 0.696 | 0/5 | 0.690 | 0/5 |
| Word length CV | 0.354 | 0.421 | 0/5 | 0.417 | 0/5 |
| R on last words | 0.615 | 0.490 | 0/5 | 0.592 | 0/5 |
| **Traits missed, median** | | **1** | | **1** | |
| Singletons | 67.9% | 63.6% | | 66.3% | |
| Split share, whole section | 41.2% | 34.8% | | 28.3% | |
| h2 (chars) | 1.996 | 2.212 | | 2.227 | |
| Edge coupling (gates) | 0.250 | 0.266 | | 0.239 | |
| Reader, lowest |  | 99.41% | | 99.43% | |

Missed per seed, 4 tables, q 1.00: 700 wordmi; 701 wordmi; 702 types; 703 wordmi; 704 wordmi.

Missed per seed, 6 tables, q 0.70: 700 types; 701 types; 702 types; 703 types; 704 types.

### Section A

| Measure | Voynich A | Chosen: 4 tables, q 1.00 | Seeds missing | T535 and T1834: 6 tables, q 0.70 | Seeds missing |
|---|---:|---:|---:|---:|---:|
| Edge coupling (T448) | 0.119 | 0.093 | 1/5 | 0.096 | 0/5 |
| R | 0.084 | 0.062 | 3/5 | 0.065 | 0/5 |
| Line reset | 0.005 | 0.080 | 0/5 | 0.067 | 0/5 |
| Word-pair MI | 0.060 | 0.085 | 5/5 | 0.068 | 1/5 |
| Near repeats | 24.9% | 34.5% | 4/5 | 37.0% | 3/5 |
| One-edit neighbors | 99.9% | 98.8% | 0/5 | 98.3% | 0/5 |
| Halves MI | 0.189 | 0.260 | 5/5 | 0.244 | 5/5 |
| Vocabulary drift rho | 0.267 | 0.323 | 0/5 | 0.254 | 0/5 |
| Types per 10k | 2,966 | 2,911 | 0/5 | 3,143 | 0/5 |
| MF | 0.775 | 0.712 | 0/5 | 0.706 | 0/5 |
| Word length CV | 0.390 | 0.419 | 0/5 | 0.417 | 0/5 |
| R on last words | 0.491 | 0.519 | 0/5 | 0.591 | 1/5 |
| **Traits missed, median** | | **4** | | **2** | |
| Singletons | 68.8% | 66.4% | | 68.7% | |
| Split share, whole section | 33.2% | 21.0% | | 16.6% | |
| h2 (chars) | 2.143 | 2.165 | | 2.199 | |
| Edge coupling (gates) | 0.138 | 0.122 | | 0.127 | |
| Reader, lowest |  | 99.21% | | 99.31% | |

Missed per seed, 4 tables, q 1.00: 700 R, wordmi, near, halves; 701 edge, R, wordmi, near, halves; 702 wordmi, near, halves; 703 wordmi, halves; 704 R, wordmi, near, halves.

Missed per seed, 6 tables, q 0.70: 700 near, halves, Rlast; 701 near, halves; 702 wordmi, halves; 703 near, halves; 704 halves.
<!-- end held -->

## Full fit grid

Medians of seeds 690 to 692 in B. Outside band is the tie-break distance. ◀ marks the chosen cell. The T535 row is
T1834's committed fit values and takes no part in the choice.

<!-- grid -->
| n | q | Misses | Traits missed (seeds of 3) | Types per 10k | Split | Singletons | h2 | Edge | Edge (gates) | R | Word-pair MI | Near repeats | Reader, lowest | Outside band |
|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 0.70 | 3 | R 3, edge 3, near 2 | 2,714 | 34.2% | 65.0% | 2.248 | 0.103 | 0.127 | 0.073 | 0.084 | 39.5% | 99.47% | 0.294 |
| 4 | 0.80 | 2 | R 3, edge 3, near 1 | 2,757 | 33.7% | 65.4% | 2.251 | 0.124 | 0.158 | 0.090 | 0.090 | 35.7% | 99.41% | 0.201 |
| 4 | 0.90 | 2 | edge 3, near 1, wordmi 3 | 2,748 | 31.0% | 65.2% | 2.259 | 0.155 | 0.200 | 0.113 | 0.103 | 31.1% | 99.44% | 0.061 |
| 4 | 1.00 ◀ | 1 | wordmi 3 | 2,760 | 31.8% | 65.1% | 2.262 | 0.203 | 0.264 | 0.146 | 0.112 | 30.9% | 99.59% | 0.000 |
| 5 | 0.70 | 2 | drift 1, near 2, types 3, wordmi 2 | 3,056 | 27.0% | 65.3% | 2.208 | 0.193 | 0.244 | 0.130 | 0.103 | 21.7% | 99.42% | 0.169 |
| 5 | 0.80 | 3 | near 2, types 3, wordmi 3 | 3,054 | 26.5% | 65.7% | 2.209 | 0.252 | 0.320 | 0.168 | 0.120 | 17.2% | 99.44% | 0.180 |
| 5 | 0.90 | 5 | R 3, edge 3, near 3, types 3, wordmi 3 | 3,032 | 26.4% | 65.1% | 2.215 | 0.323 | 0.421 | 0.217 | 0.151 | 8.8% | 99.51% | 0.359 |
| 5 | 1.00 | 5 | R 3, edge 3, near 3, types 2, wordmi 3 | 3,013 | 27.0% | 64.9% | 2.224 | 0.408 | 0.566 | 0.271 | 0.179 | 2.6% | 99.62% | 0.710 |
| 6 | 0.70 (T535) | 1 | types 3 | 3,087 | 27.1% | 66.3% | 2.223 | 0.194 | 0.242 | 0.131 | 0.095 | 29.0% | 99.30% | 0.180 |
<!-- end grid -->

## Reading notes

- **Which edge coupling.** The issue sets ".127 against .225". Those are two measures: .127 is the `gates.py` value at
  4 tables (Voynich .250), and .225 is the T448 trait (.103 at 4 tables). The plan fixed the T448 trait before the run.
  The `gates.py` value of the chosen cell, held out, is .266 against .250, so either reading restores coupling.
- **The reader at q 1.0.** The imported reader takes log(0) there, so it reads with .999. The plan says so, and it was
  fixed before any value. No earlier result used q above .70.
- **A's strictness.** A runs at 5/7 of B's q, .714 in the chosen cell.

## What the plan got wrong

No bar, rule or reading changed after a value was seen. No error that changes a value was found.

## Commands

Run from the worktree root. WORK is a folder outside the repository. Python 3.14.5, up to two processes at
`nice -n 10`.

| Command | Exit | Output |
|---|---:|---|
| `sh scripts/t1835_run.sh WORK results/t1835 control` | 0 | [control.json](control.json) |
| `sh scripts/t1835_run.sh WORK results/t1835 hashseeds` | 0 | [hashseeds.json](hashseeds.json) |
| `sh scripts/t1835_run.sh WORK results/t1835 fit` | 0 | [fit.json](fit.json) |
| `sh scripts/t1835_run.sh WORK results/t1835 heldout` | 0 | [heldout.json](heldout.json), [texts](texts) |
| `sh scripts/t1835_rerun.sh WORK/rerun` | 0 | all four stages again, 24 files identical |
| `python3.14 -B scripts/t1835_report.py` | 0 | the held-out tables, the fit grid and `t1835.svg` |

The report script stopped once (exit 1) on its own axis check, because 5-table coupling ran past the y axis. The range
was widened.
