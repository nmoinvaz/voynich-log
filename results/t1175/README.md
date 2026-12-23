# T1175 · Does T735 reproduce on a replay of its own scripts?

**Supported.** The replayed `tables.md` and `control.txt` are byte-identical to T735's.
The graph differs only in the footnote's host line.
F830 prints three numbers .01 too high. These are rounding slips in the ledger row,
not differences between runs. None changes the line-level decision.

This replay says nothing about why doubtful spaces gather on lines.

![Repeated marks in the replay](replay/t735.svg)

## F830 rounding

The old README rounded to three places, and F830 rounded those again.
All three are on `findings.csv:831`.

| F830 prints | Computed | Rounded once | Computed value at |
|---|---:|---:|---|
| `2.52` | `2.514626` | 2.51 | `results/t735/tables.md:33` |
| `2.17` | `2.164859` | 2.16 | `results/t735/tables.md:33` |
| `.89` | `0.884898` | .88 | `results/t735/tables.md:48` |

## Values matching

| Source | Matching |
|---|---:|
| tables.md | 770 of 770 |
| README.md | 90 of 90 |
| F830 | 26 of 29 |
| control.txt | 1 of 1 |
| t735.svg | 12 of 12 |

## Commands

See [plan.md](plan.md). `scripts/t1175_run.sh` ran T735's commands, one process at
`nice -n 10`, with Python 3.14.10, numpy 2.5.5 and `-I -B`. The old scripts ran
unchanged. `scripts/t1175_graph.py` is a sed copy of `t735_graph.py` that writes into
`results/t1175/replay`. The solver was not called. No replayed file exceeds 100 kB, so
all are committed and there is no `texts.sha256`.

```sh
scripts/t1175_run.sh
python3.14 -I -B scripts/t1175_compare.py
```

| Run | Exit | Seconds |
|---|---:|---:|
| control | 0 | 1 |
| score | 0 | 12 |
| mutate-exchange | 1 | 1 |
| mutate-page | 1 | 0 |
| mutate-odds | 1 | 0 |
| mutate-edge | 1 | 0 |
| graph | 0 | 0 |

The four `mutate` runs are deliberate faults and should exit 1.

## Checks and prose claims

| Claim | Holds |
|---|---|
| control and score exit 0, so the T680 inventory, exchange-mean and T680 odds checks pass | yes |
| `--mutate=exchange` stops at the `exact expectation` check | yes |
| `--mutate=page` stops at the `page weights` check | yes |
| `--mutate=odds` stops at the `known MH` check | yes |
| `--mutate=edge` stops at the `decision boundaries` check | yes |
| Pooled decision is line-level | yes |
| Section B alone of All, A and B has a ZL interval spanning one | yes |
| Agreement odds ratio is above one in every section and hand | yes |
| Pooled drawing-break intervals include one | yes |
| Lower odds at paragraph ends and higher in the middle, both readings | yes |

## Every compared number

In the README.md and F830 rows, the Replay column is rounded once to the printed places.

| Source | Item | T735 | Replay | Match |
|---|---|---|---|---|
| tables.md | Inventory, ZL: ZL-frame | 4119 | 4119 | yes |
| tables.md | Inventory, ZL: Missing | 0 | 0 | yes |
| tables.md | Inventory, ZL: No-gap | 28 | 28 | yes |
| tables.md | Inventory, ZL: Eligible | 4091 | 4091 | yes |
| tables.md | Inventory, ZL: Original-commas | 2460 | 2460 | yes |
| tables.md | Inventory, ZL: Used-commas | 2412 | 2412 | yes |
| tables.md | Inventory, ZL: Used-gaps | 29684 | 29684 | yes |
| tables.md | Inventory, GC: ZL-frame | 4119 | 4119 | yes |
| tables.md | Inventory, GC: Missing | 0 | 0 | yes |
| tables.md | Inventory, GC: No-gap | 31 | 31 | yes |
| tables.md | Inventory, GC: Eligible | 4088 | 4088 | yes |
| tables.md | Inventory, GC: Original-commas | 2242 | 2242 | yes |
| tables.md | Inventory, GC: Used-commas | 2171 | 2171 | yes |
| tables.md | Inventory, GC: Used-gaps | 31413 | 31413 | yes |
| tables.md | Repeated marks, All ZL: Pages | 206 | 206 | yes |
| tables.md | Repeated marks, All ZL: Lines | 4091 | 4091 | yes |
| tables.md | Repeated marks, All ZL: Marked | 1679 | 1679 | yes |
| tables.md | Repeated marks, All ZL: At-least-two | 524 | 524 | yes |
| tables.md | Repeated marks, All ZL: Mean | 497.135900 | 497.135900 | yes |
| tables.md | Repeated marks, All ZL: Exact | 497.222656 | 497.222656 | yes |
| tables.md | Repeated marks, All ZL: SD | 12.783577 | 12.783577 | yes |
| tables.md | Repeated marks, All ZL: Upper-p | 0.020898 | 0.020898 | yes |
| tables.md | Repeated marks, All ZL: Ratio | 1.054038 | 1.054038 | yes |
| tables.md | Repeated marks, All ZL: Low | 1.009063 | 1.009063 | yes |
| tables.md | Repeated marks, All ZL: High | 1.102027 | 1.102027 | yes |
| tables.md | Repeated marks, All ZL: Empty | 0 | 0 | yes |
| tables.md | Repeated marks, All GC: Pages | 206 | 206 | yes |
| tables.md | Repeated marks, All GC: Lines | 4088 | 4088 | yes |
| tables.md | Repeated marks, All GC: Marked | 1446 | 1446 | yes |
| tables.md | Repeated marks, All GC: At-least-two | 522 | 522 | yes |
| tables.md | Repeated marks, All GC: Mean | 450.929000 | 450.929000 | yes |
| tables.md | Repeated marks, All GC: Exact | 451.122173 | 451.122173 | yes |
| tables.md | Repeated marks, All GC: SD | 11.787789 | 11.787789 | yes |
| tables.md | Repeated marks, All GC: Upper-p | 0.000100 | 0.000100 | yes |
| tables.md | Repeated marks, All GC: Ratio | 1.157610 | 1.157610 | yes |
| tables.md | Repeated marks, All GC: Low | 1.089520 | 1.089520 | yes |
| tables.md | Repeated marks, All GC: High | 1.240057 | 1.240057 | yes |
| tables.md | Repeated marks, All GC: Empty | 0 | 0 | yes |
| tables.md | Repeated marks, A ZL: Pages | 114 | 114 | yes |
| tables.md | Repeated marks, A ZL: Lines | 1549 | 1549 | yes |
| tables.md | Repeated marks, A ZL: Marked | 558 | 558 | yes |
| tables.md | Repeated marks, A ZL: At-least-two | 169 | 169 | yes |
| tables.md | Repeated marks, A ZL: Mean | 149.726600 | 149.726600 | yes |
| tables.md | Repeated marks, A ZL: Exact | 149.755580 | 149.755580 | yes |
| tables.md | Repeated marks, A ZL: SD | 7.202170 | 7.202170 | yes |
| tables.md | Repeated marks, A ZL: Upper-p | 0.005000 | 0.005000 | yes |
| tables.md | Repeated marks, A ZL: Ratio | 1.128724 | 1.128724 | yes |
| tables.md | Repeated marks, A ZL: Low | 1.037333 | 1.037333 | yes |
| tables.md | Repeated marks, A ZL: High | 1.236448 | 1.236448 | yes |
| tables.md | Repeated marks, A ZL: Empty | 0 | 0 | yes |
| tables.md | Repeated marks, A GC: Pages | 114 | 114 | yes |
| tables.md | Repeated marks, A GC: Lines | 1548 | 1548 | yes |
| tables.md | Repeated marks, A GC: Marked | 430 | 430 | yes |
| tables.md | Repeated marks, A GC: At-least-two | 130 | 130 | yes |
| tables.md | Repeated marks, A GC: Mean | 92.110300 | 92.110300 | yes |
| tables.md | Repeated marks, A GC: Exact | 92.174007 | 92.174007 | yes |
| tables.md | Repeated marks, A GC: SD | 6.225282 | 6.225282 | yes |
| tables.md | Repeated marks, A GC: Upper-p | 0.000100 | 0.000100 | yes |
| tables.md | Repeated marks, A GC: Ratio | 1.411351 | 1.411351 | yes |
| tables.md | Repeated marks, A GC: Low | 1.255129 | 1.255129 | yes |
| tables.md | Repeated marks, A GC: High | 1.579289 | 1.579289 | yes |
| tables.md | Repeated marks, A GC: Empty | 0 | 0 | yes |
| tables.md | Repeated marks, B ZL: Pages | 82 | 82 | yes |
| tables.md | Repeated marks, B ZL: Lines | 2452 | 2452 | yes |
| tables.md | Repeated marks, B ZL: Marked | 1104 | 1104 | yes |
| tables.md | Repeated marks, B ZL: At-least-two | 352 | 352 | yes |
| tables.md | Repeated marks, B ZL: Mean | 345.155200 | 345.155200 | yes |
| tables.md | Repeated marks, B ZL: Exact | 345.209545 | 345.209545 | yes |
| tables.md | Repeated marks, B ZL: SD | 10.461372 | 10.461372 | yes |
| tables.md | Repeated marks, B ZL: Upper-p | 0.269173 | 0.269173 | yes |
| tables.md | Repeated marks, B ZL: Ratio | 1.019831 | 1.019831 | yes |
| tables.md | Repeated marks, B ZL: Low | 0.970217 | 0.970217 | yes |
| tables.md | Repeated marks, B ZL: High | 1.074390 | 1.074390 | yes |
| tables.md | Repeated marks, B ZL: Empty | 0 | 0 | yes |
| tables.md | Repeated marks, B GC: Pages | 82 | 82 | yes |
| tables.md | Repeated marks, B GC: Lines | 2450 | 2450 | yes |
| tables.md | Repeated marks, B GC: Marked | 999 | 999 | yes |
| tables.md | Repeated marks, B GC: At-least-two | 384 | 384 | yes |
| tables.md | Repeated marks, B GC: Mean | 354.172500 | 354.172500 | yes |
| tables.md | Repeated marks, B GC: Exact | 354.291479 | 354.291479 | yes |
| tables.md | Repeated marks, B GC: SD | 9.838412 | 9.838412 | yes |
| tables.md | Repeated marks, B GC: Upper-p | 0.002400 | 0.002400 | yes |
| tables.md | Repeated marks, B GC: Ratio | 1.084217 | 1.084217 | yes |
| tables.md | Repeated marks, B GC: Low | 1.023273 | 1.023273 | yes |
| tables.md | Repeated marks, B GC: High | 1.169141 | 1.169141 | yes |
| tables.md | Repeated marks, B GC: Empty | 0 | 0 | yes |
| tables.md | Repeated marks, H1 ZL: Pages | 112 | 112 | yes |
| tables.md | Repeated marks, H1 ZL: Lines | 1469 | 1469 | yes |
| tables.md | Repeated marks, H1 ZL: Marked | 518 | 518 | yes |
| tables.md | Repeated marks, H1 ZL: At-least-two | 155 | 155 | yes |
| tables.md | Repeated marks, H1 ZL: Mean | 135.758900 | 135.758900 | yes |
| tables.md | Repeated marks, H1 ZL: Exact | 135.784514 | 135.784514 | yes |
| tables.md | Repeated marks, H1 ZL: SD | 6.935602 | 6.935602 | yes |
| tables.md | Repeated marks, H1 ZL: Upper-p | 0.004700 | 0.004700 | yes |
| tables.md | Repeated marks, H1 ZL: Ratio | 1.141730 | 1.141730 | yes |
| tables.md | Repeated marks, H1 ZL: Low | 1.048836 | 1.048836 | yes |
| tables.md | Repeated marks, H1 ZL: High | 1.252987 | 1.252987 | yes |
| tables.md | Repeated marks, H1 ZL: Empty | 0 | 0 | yes |
| tables.md | Repeated marks, H1 GC: Pages | 112 | 112 | yes |
| tables.md | Repeated marks, H1 GC: Lines | 1468 | 1468 | yes |
| tables.md | Repeated marks, H1 GC: Marked | 403 | 403 | yes |
| tables.md | Repeated marks, H1 GC: At-least-two | 120 | 120 | yes |
| tables.md | Repeated marks, H1 GC: Mean | 84.895800 | 84.895800 | yes |
| tables.md | Repeated marks, H1 GC: Exact | 84.925230 | 84.925230 | yes |
| tables.md | Repeated marks, H1 GC: SD | 5.978958 | 5.978958 | yes |
| tables.md | Repeated marks, H1 GC: Upper-p | 0.000100 | 0.000100 | yes |
| tables.md | Repeated marks, H1 GC: Ratio | 1.413497 | 1.413497 | yes |
| tables.md | Repeated marks, H1 GC: Low | 1.249749 | 1.249749 | yes |
| tables.md | Repeated marks, H1 GC: High | 1.595822 | 1.595822 | yes |
| tables.md | Repeated marks, H1 GC: Empty | 0 | 0 | yes |
| tables.md | Repeated marks, H2 ZL: Pages | 46 | 46 | yes |
| tables.md | Repeated marks, H2 ZL: Lines | 1214 | 1214 | yes |
| tables.md | Repeated marks, H2 ZL: Marked | 519 | 519 | yes |
| tables.md | Repeated marks, H2 ZL: At-least-two | 150 | 150 | yes |
| tables.md | Repeated marks, H2 ZL: Mean | 148.169300 | 148.169300 | yes |
| tables.md | Repeated marks, H2 ZL: Exact | 148.121419 | 148.121419 | yes |
| tables.md | Repeated marks, H2 ZL: SD | 7.113131 | 7.113131 | yes |
| tables.md | Repeated marks, H2 ZL: Upper-p | 0.427057 | 0.427057 | yes |
| tables.md | Repeated marks, H2 ZL: Ratio | 1.012355 | 1.012355 | yes |
| tables.md | Repeated marks, H2 ZL: Low | 0.920266 | 0.920266 | yes |
| tables.md | Repeated marks, H2 ZL: High | 1.103622 | 1.103622 | yes |
| tables.md | Repeated marks, H2 ZL: Empty | 0 | 0 | yes |
| tables.md | Repeated marks, H2 GC: Pages | 46 | 46 | yes |
| tables.md | Repeated marks, H2 GC: Lines | 1212 | 1212 | yes |
| tables.md | Repeated marks, H2 GC: Marked | 363 | 363 | yes |
| tables.md | Repeated marks, H2 GC: At-least-two | 94 | 94 | yes |
| tables.md | Repeated marks, H2 GC: Mean | 77.052200 | 77.052200 | yes |
| tables.md | Repeated marks, H2 GC: Exact | 77.066874 | 77.066874 | yes |
| tables.md | Repeated marks, H2 GC: SD | 5.760250 | 5.760250 | yes |
| tables.md | Repeated marks, H2 GC: Upper-p | 0.002200 | 0.002200 | yes |
| tables.md | Repeated marks, H2 GC: Ratio | 1.219952 | 1.219952 | yes |
| tables.md | Repeated marks, H2 GC: Low | 1.077660 | 1.077660 | yes |
| tables.md | Repeated marks, H2 GC: High | 1.375364 | 1.375364 | yes |
| tables.md | Repeated marks, H2 GC: Empty | 0 | 0 | yes |
| tables.md | Repeated marks, H3 ZL: Pages | 31 | 31 | yes |
| tables.md | Repeated marks, H3 ZL: Lines | 1185 | 1185 | yes |
| tables.md | Repeated marks, H3 ZL: Marked | 566 | 566 | yes |
| tables.md | Repeated marks, H3 ZL: At-least-two | 196 | 196 | yes |
| tables.md | Repeated marks, H3 ZL: Mean | 193.579900 | 193.579900 | yes |
| tables.md | Repeated marks, H3 ZL: Exact | 193.723523 | 193.723523 | yes |
| tables.md | Repeated marks, H3 ZL: SD | 7.595829 | 7.595829 | yes |
| tables.md | Repeated marks, H3 ZL: Upper-p | 0.398260 | 0.398260 | yes |
| tables.md | Repeated marks, H3 ZL: Ratio | 1.012502 | 1.012502 | yes |
| tables.md | Repeated marks, H3 ZL: Low | 0.953219 | 0.953219 | yes |
| tables.md | Repeated marks, H3 ZL: High | 1.076821 | 1.076821 | yes |
| tables.md | Repeated marks, H3 ZL: Empty | 0 | 0 | yes |
| tables.md | Repeated marks, H3 GC: Pages | 31 | 31 | yes |
| tables.md | Repeated marks, H3 GC: Lines | 1185 | 1185 | yes |
| tables.md | Repeated marks, H3 GC: Marked | 614 | 614 | yes |
| tables.md | Repeated marks, H3 GC: At-least-two | 284 | 284 | yes |
| tables.md | Repeated marks, H3 GC: Mean | 271.371400 | 271.371400 | yes |
| tables.md | Repeated marks, H3 GC: Exact | 271.516256 | 271.516256 | yes |
| tables.md | Repeated marks, H3 GC: SD | 7.893318 | 7.893318 | yes |
| tables.md | Repeated marks, H3 GC: Upper-p | 0.056594 | 0.056594 | yes |
| tables.md | Repeated marks, H3 GC: Ratio | 1.046536 | 1.046536 | yes |
| tables.md | Repeated marks, H3 GC: Low | 0.968900 | 0.968900 | yes |
| tables.md | Repeated marks, H3 GC: High | 1.138058 | 1.138058 | yes |
| tables.md | Repeated marks, H3 GC: Empty | 0 | 0 | yes |
| tables.md | Same line, All: Pages | 206 | 206 | yes |
| tables.md | Same line, All: Lines | 4086 | 4086 | yes |
| tables.md | Same line, All: Expected-both | 642.284353 | 642.284353 | yes |
| tables.md | Same line, All: Both | 821 | 821 | yes |
| tables.md | Same line, All: ZL-marked | 1678 | 1678 | yes |
| tables.md | Same line, All: GC-if-ZL | 0.489273 | 0.489273 | yes |
| tables.md | Same line, All: GC-only | 625 | 625 | yes |
| tables.md | Same line, All: ZL-plain | 2408 | 2408 | yes |
| tables.md | Same line, All: GC-if-plain | 0.259551 | 0.259551 | yes |
| tables.md | Same line, All: GC-rate | 0.353891 | 0.353891 | yes |
| tables.md | Same line, All: MH | 2.514626 | 2.514626 | yes |
| tables.md | Same line, All: Low | 2.164859 | 2.164859 | yes |
| tables.md | Same line, All: High | 2.943592 | 2.943592 | yes |
| tables.md | Same line, All: Empty | 0 | 0 | yes |
| tables.md | Same line, A: Pages | 114 | 114 | yes |
| tables.md | Same line, A: Lines | 1546 | 1546 | yes |
| tables.md | Same line, A: Expected-both | 173.114510 | 173.114510 | yes |
| tables.md | Same line, A: Both | 241 | 241 | yes |
| tables.md | Same line, A: ZL-marked | 558 | 558 | yes |
| tables.md | Same line, A: GC-if-ZL | 0.431900 | 0.431900 | yes |
| tables.md | Same line, A: GC-only | 189 | 189 | yes |
| tables.md | Same line, A: ZL-plain | 988 | 988 | yes |
| tables.md | Same line, A: GC-if-plain | 0.191296 | 0.191296 | yes |
| tables.md | Same line, A: GC-rate | 0.278137 | 0.278137 | yes |
| tables.md | Same line, A: MH | 2.935540 | 2.935540 | yes |
| tables.md | Same line, A: Low | 2.289171 | 2.289171 | yes |
| tables.md | Same line, A: High | 3.738852 | 3.738852 | yes |
| tables.md | Same line, A: Empty | 0 | 0 | yes |
| tables.md | Same line, B: Pages | 82 | 82 | yes |
| tables.md | Same line, B: Lines | 2450 | 2450 | yes |
| tables.md | Same line, B: Expected-both | 464.605557 | 464.605557 | yes |
| tables.md | Same line, B: Both | 573 | 573 | yes |
| tables.md | Same line, B: ZL-marked | 1103 | 1103 | yes |
| tables.md | Same line, B: GC-if-ZL | 0.519492 | 0.519492 | yes |
| tables.md | Same line, B: GC-only | 426 | 426 | yes |
| tables.md | Same line, B: ZL-plain | 1347 | 1347 | yes |
| tables.md | Same line, B: GC-if-plain | 0.316258 | 0.316258 | yes |
| tables.md | Same line, B: GC-rate | 0.407755 | 0.407755 | yes |
| tables.md | Same line, B: MH | 2.321445 | 2.321445 | yes |
| tables.md | Same line, B: Low | 1.894599 | 1.894599 | yes |
| tables.md | Same line, B: High | 2.856744 | 2.856744 | yes |
| tables.md | Same line, B: Empty | 0 | 0 | yes |
| tables.md | Same line, H1: Pages | 112 | 112 | yes |
| tables.md | Same line, H1: Lines | 1466 | 1466 | yes |
| tables.md | Same line, H1: Expected-both | 159.527268 | 159.527268 | yes |
| tables.md | Same line, H1: Both | 221 | 221 | yes |
| tables.md | Same line, H1: ZL-marked | 518 | 518 | yes |
| tables.md | Same line, H1: GC-if-ZL | 0.426641 | 0.426641 | yes |
| tables.md | Same line, H1: GC-only | 182 | 182 | yes |
| tables.md | Same line, H1: ZL-plain | 948 | 948 | yes |
| tables.md | Same line, H1: GC-if-plain | 0.191983 | 0.191983 | yes |
| tables.md | Same line, H1: GC-rate | 0.274898 | 0.274898 | yes |
| tables.md | Same line, H1: MH | 2.845603 | 2.845603 | yes |
| tables.md | Same line, H1: Low | 2.212471 | 2.212471 | yes |
| tables.md | Same line, H1: High | 3.680933 | 3.680933 | yes |
| tables.md | Same line, H1: Empty | 0 | 0 | yes |
| tables.md | Same line, H2: Pages | 46 | 46 | yes |
| tables.md | Same line, H2: Lines | 1212 | 1212 | yes |
| tables.md | Same line, H2: Expected-both | 159.202960 | 159.202960 | yes |
| tables.md | Same line, H2: Both | 207 | 207 | yes |
| tables.md | Same line, H2: ZL-marked | 518 | 518 | yes |
| tables.md | Same line, H2: GC-if-ZL | 0.399614 | 0.399614 | yes |
| tables.md | Same line, H2: GC-only | 156 | 156 | yes |
| tables.md | Same line, H2: ZL-plain | 694 | 694 | yes |
| tables.md | Same line, H2: GC-if-plain | 0.224784 | 0.224784 | yes |
| tables.md | Same line, H2: GC-rate | 0.299505 | 0.299505 | yes |
| tables.md | Same line, H2: MH | 2.265263 | 2.265263 | yes |
| tables.md | Same line, H2: Low | 1.769057 | 1.769057 | yes |
| tables.md | Same line, H2: High | 2.977375 | 2.977375 | yes |
| tables.md | Same line, H2: Empty | 0 | 0 | yes |
| tables.md | Same line, H3: Pages | 31 | 31 | yes |
| tables.md | Same line, H3: Lines | 1185 | 1185 | yes |
| tables.md | Same line, H3: Expected-both | 294.952435 | 294.952435 | yes |
| tables.md | Same line, H3: Both | 352 | 352 | yes |
| tables.md | Same line, H3: ZL-marked | 566 | 566 | yes |
| tables.md | Same line, H3: GC-if-ZL | 0.621908 | 0.621908 | yes |
| tables.md | Same line, H3: GC-only | 262 | 262 | yes |
| tables.md | Same line, H3: ZL-plain | 619 | 619 | yes |
| tables.md | Same line, H3: GC-if-plain | 0.423263 | 0.423263 | yes |
| tables.md | Same line, H3: GC-rate | 0.518143 | 0.518143 | yes |
| tables.md | Same line, H3: MH | 2.323994 | 2.323994 | yes |
| tables.md | Same line, H3: Low | 1.679516 | 1.679516 | yes |
| tables.md | Same line, H3: High | 3.137275 | 3.137275 | yes |
| tables.md | Same line, H3: Empty | 0 | 0 | yes |
| tables.md | Position, All ZL First: Marked | 330 | 330 | yes |
| tables.md | Position, All ZL First: Inside | 737 | 737 | yes |
| tables.md | Position, All ZL First: Rate | 0.447761 | 0.447761 | yes |
| tables.md | Position, All ZL First: Other-marked | 1349 | 1349 | yes |
| tables.md | Position, All ZL First: Outside | 3354 | 3354 | yes |
| tables.md | Position, All ZL First: Other-rate | 0.402206 | 0.402206 | yes |
| tables.md | Position, All ZL First: Overall | 0.410413 | 0.410413 | yes |
| tables.md | Position, All ZL First: MH | 1.133477 | 1.133477 | yes |
| tables.md | Position, All ZL First: Low | 0.963314 | 0.963314 | yes |
| tables.md | Position, All ZL First: High | 1.341989 | 1.341989 | yes |
| tables.md | Position, All ZL First: Empty | 0 | 0 | yes |
| tables.md | Position, All ZL Middle: Marked | 1110 | 1110 | yes |
| tables.md | Position, All ZL Middle: Inside | 2630 | 2630 | yes |
| tables.md | Position, All ZL Middle: Rate | 0.422053 | 0.422053 | yes |
| tables.md | Position, All ZL Middle: Other-marked | 569 | 569 | yes |
| tables.md | Position, All ZL Middle: Outside | 1461 | 1461 | yes |
| tables.md | Position, All ZL Middle: Other-rate | 0.389459 | 0.389459 | yes |
| tables.md | Position, All ZL Middle: Overall | 0.410413 | 0.410413 | yes |
| tables.md | Position, All ZL Middle: MH | 1.305301 | 1.305301 | yes |
| tables.md | Position, All ZL Middle: Low | 1.123027 | 1.123027 | yes |
| tables.md | Position, All ZL Middle: High | 1.510906 | 1.510906 | yes |
| tables.md | Position, All ZL Middle: Empty | 0 | 0 | yes |
| tables.md | Position, All ZL Final: Marked | 240 | 240 | yes |
| tables.md | Position, All ZL Final: Inside | 725 | 725 | yes |
| tables.md | Position, All ZL Final: Rate | 0.331034 | 0.331034 | yes |
| tables.md | Position, All ZL Final: Other-marked | 1439 | 1439 | yes |
| tables.md | Position, All ZL Final: Outside | 3366 | 3366 | yes |
| tables.md | Position, All ZL Final: Other-rate | 0.427510 | 0.427510 | yes |
| tables.md | Position, All ZL Final: Overall | 0.410413 | 0.410413 | yes |
| tables.md | Position, All ZL Final: MH | 0.590644 | 0.590644 | yes |
| tables.md | Position, All ZL Final: Low | 0.496103 | 0.496103 | yes |
| tables.md | Position, All ZL Final: High | 0.698042 | 0.698042 | yes |
| tables.md | Position, All ZL Final: Empty | 0 | 0 | yes |
| tables.md | Position, All ZL Drawing: Marked | 241 | 241 | yes |
| tables.md | Position, All ZL Drawing: Inside | 615 | 615 | yes |
| tables.md | Position, All ZL Drawing: Rate | 0.391870 | 0.391870 | yes |
| tables.md | Position, All ZL Drawing: Other-marked | 1438 | 1438 | yes |
| tables.md | Position, All ZL Drawing: Outside | 3476 | 3476 | yes |
| tables.md | Position, All ZL Drawing: Other-rate | 0.413694 | 0.413694 | yes |
| tables.md | Position, All ZL Drawing: Overall | 0.410413 | 0.410413 | yes |
| tables.md | Position, All ZL Drawing: MH | 0.980099 | 0.980099 | yes |
| tables.md | Position, All ZL Drawing: Low | 0.715382 | 0.715382 | yes |
| tables.md | Position, All ZL Drawing: High | 1.316849 | 1.316849 | yes |
| tables.md | Position, All ZL Drawing: Empty | 0 | 0 | yes |
| tables.md | Position, All GC First: Marked | 291 | 291 | yes |
| tables.md | Position, All GC First: Inside | 776 | 776 | yes |
| tables.md | Position, All GC First: Rate | 0.375000 | 0.375000 | yes |
| tables.md | Position, All GC First: Other-marked | 1155 | 1155 | yes |
| tables.md | Position, All GC First: Outside | 3312 | 3312 | yes |
| tables.md | Position, All GC First: Other-rate | 0.348732 | 0.348732 | yes |
| tables.md | Position, All GC First: Overall | 0.353718 | 0.353718 | yes |
| tables.md | Position, All GC First: MH | 0.884898 | 0.884898 | yes |
| tables.md | Position, All GC First: Low | 0.755092 | 0.755092 | yes |
| tables.md | Position, All GC First: High | 1.033630 | 1.033630 | yes |
| tables.md | Position, All GC First: Empty | 0 | 0 | yes |
| tables.md | Position, All GC Middle: Marked | 903 | 903 | yes |
| tables.md | Position, All GC Middle: Inside | 2556 | 2556 | yes |
| tables.md | Position, All GC Middle: Rate | 0.353286 | 0.353286 | yes |
| tables.md | Position, All GC Middle: Other-marked | 543 | 543 | yes |
| tables.md | Position, All GC Middle: Outside | 1532 | 1532 | yes |
| tables.md | Position, All GC Middle: Other-rate | 0.354439 | 0.354439 | yes |
| tables.md | Position, All GC Middle: Overall | 0.353718 | 0.353718 | yes |
| tables.md | Position, All GC Middle: MH | 1.459482 | 1.459482 | yes |
| tables.md | Position, All GC Middle: Low | 1.262667 | 1.262667 | yes |
| tables.md | Position, All GC Middle: High | 1.680186 | 1.680186 | yes |
| tables.md | Position, All GC Middle: Empty | 0 | 0 | yes |
| tables.md | Position, All GC Final: Marked | 253 | 253 | yes |
| tables.md | Position, All GC Final: Inside | 762 | 762 | yes |
| tables.md | Position, All GC Final: Rate | 0.332021 | 0.332021 | yes |
| tables.md | Position, All GC Final: Other-marked | 1193 | 1193 | yes |
| tables.md | Position, All GC Final: Outside | 3326 | 3326 | yes |
| tables.md | Position, All GC Final: Other-rate | 0.358689 | 0.358689 | yes |
| tables.md | Position, All GC Final: Overall | 0.353718 | 0.353718 | yes |
| tables.md | Position, All GC Final: MH | 0.660142 | 0.660142 | yes |
| tables.md | Position, All GC Final: Low | 0.545072 | 0.545072 | yes |
| tables.md | Position, All GC Final: High | 0.780025 | 0.780025 | yes |
| tables.md | Position, All GC Final: Empty | 0 | 0 | yes |
| tables.md | Position, All GC Drawing: Marked | 182 | 182 | yes |
| tables.md | Position, All GC Drawing: Inside | 615 | 615 | yes |
| tables.md | Position, All GC Drawing: Rate | 0.295935 | 0.295935 | yes |
| tables.md | Position, All GC Drawing: Other-marked | 1264 | 1264 | yes |
| tables.md | Position, All GC Drawing: Outside | 3473 | 3473 | yes |
| tables.md | Position, All GC Drawing: Other-rate | 0.363950 | 0.363950 | yes |
| tables.md | Position, All GC Drawing: Overall | 0.353718 | 0.353718 | yes |
| tables.md | Position, All GC Drawing: MH | 1.288201 | 1.288201 | yes |
| tables.md | Position, All GC Drawing: Low | 0.954453 | 0.954453 | yes |
| tables.md | Position, All GC Drawing: High | 1.750191 | 1.750191 | yes |
| tables.md | Position, All GC Drawing: Empty | 0 | 0 | yes |
| tables.md | Position, A ZL First: Marked | 98 | 98 | yes |
| tables.md | Position, A ZL First: Inside | 234 | 234 | yes |
| tables.md | Position, A ZL First: Rate | 0.418803 | 0.418803 | yes |
| tables.md | Position, A ZL First: Other-marked | 460 | 460 | yes |
| tables.md | Position, A ZL First: Outside | 1315 | 1315 | yes |
| tables.md | Position, A ZL First: Other-rate | 0.349810 | 0.349810 | yes |
| tables.md | Position, A ZL First: Overall | 0.360232 | 0.360232 | yes |
| tables.md | Position, A ZL First: MH | 1.188798 | 1.188798 | yes |
| tables.md | Position, A ZL First: Low | 0.892317 | 0.892317 | yes |
| tables.md | Position, A ZL First: High | 1.557788 | 1.557788 | yes |
| tables.md | Position, A ZL First: Empty | 0 | 0 | yes |
| tables.md | Position, A ZL Middle: Marked | 387 | 387 | yes |
| tables.md | Position, A ZL Middle: Inside | 1088 | 1088 | yes |
| tables.md | Position, A ZL Middle: Rate | 0.355699 | 0.355699 | yes |
| tables.md | Position, A ZL Middle: Other-marked | 171 | 171 | yes |
| tables.md | Position, A ZL Middle: Outside | 461 | 461 | yes |
| tables.md | Position, A ZL Middle: Other-rate | 0.370933 | 0.370933 | yes |
| tables.md | Position, A ZL Middle: Overall | 0.360232 | 0.360232 | yes |
| tables.md | Position, A ZL Middle: MH | 1.122814 | 1.122814 | yes |
| tables.md | Position, A ZL Middle: Low | 0.890171 | 0.890171 | yes |
| tables.md | Position, A ZL Middle: High | 1.445567 | 1.445567 | yes |
| tables.md | Position, A ZL Middle: Empty | 0 | 0 | yes |
| tables.md | Position, A ZL Final: Marked | 73 | 73 | yes |
| tables.md | Position, A ZL Final: Inside | 227 | 227 | yes |
| tables.md | Position, A ZL Final: Rate | 0.321586 | 0.321586 | yes |
| tables.md | Position, A ZL Final: Other-marked | 485 | 485 | yes |
| tables.md | Position, A ZL Final: Outside | 1322 | 1322 | yes |
| tables.md | Position, A ZL Final: Other-rate | 0.366868 | 0.366868 | yes |
| tables.md | Position, A ZL Final: Overall | 0.360232 | 0.360232 | yes |
| tables.md | Position, A ZL Final: MH | 0.690302 | 0.690302 | yes |
| tables.md | Position, A ZL Final: Low | 0.496602 | 0.496602 | yes |
| tables.md | Position, A ZL Final: High | 0.932000 | 0.932000 | yes |
| tables.md | Position, A ZL Final: Empty | 0 | 0 | yes |
| tables.md | Position, A ZL Drawing: Marked | 154 | 154 | yes |
| tables.md | Position, A ZL Drawing: Inside | 428 | 428 | yes |
| tables.md | Position, A ZL Drawing: Rate | 0.359813 | 0.359813 | yes |
| tables.md | Position, A ZL Drawing: Other-marked | 404 | 404 | yes |
| tables.md | Position, A ZL Drawing: Outside | 1121 | 1121 | yes |
| tables.md | Position, A ZL Drawing: Other-rate | 0.360393 | 0.360393 | yes |
| tables.md | Position, A ZL Drawing: Overall | 0.360232 | 0.360232 | yes |
| tables.md | Position, A ZL Drawing: MH | 0.917148 | 0.917148 | yes |
| tables.md | Position, A ZL Drawing: Low | 0.631214 | 0.631214 | yes |
| tables.md | Position, A ZL Drawing: High | 1.341172 | 1.341172 | yes |
| tables.md | Position, A ZL Drawing: Empty | 0 | 0 | yes |
| tables.md | Position, A GC First: Marked | 66 | 66 | yes |
| tables.md | Position, A GC First: Inside | 233 | 233 | yes |
| tables.md | Position, A GC First: Rate | 0.283262 | 0.283262 | yes |
| tables.md | Position, A GC First: Other-marked | 364 | 364 | yes |
| tables.md | Position, A GC First: Outside | 1315 | 1315 | yes |
| tables.md | Position, A GC First: Other-rate | 0.276806 | 0.276806 | yes |
| tables.md | Position, A GC First: Overall | 0.277778 | 0.277778 | yes |
| tables.md | Position, A GC First: MH | 0.948041 | 0.948041 | yes |
| tables.md | Position, A GC First: Low | 0.697618 | 0.697618 | yes |
| tables.md | Position, A GC First: High | 1.275029 | 1.275029 | yes |
| tables.md | Position, A GC First: Empty | 0 | 0 | yes |
| tables.md | Position, A GC Middle: Marked | 315 | 315 | yes |
| tables.md | Position, A GC Middle: Inside | 1091 | 1091 | yes |
| tables.md | Position, A GC Middle: Rate | 0.288726 | 0.288726 | yes |
| tables.md | Position, A GC Middle: Other-marked | 115 | 115 | yes |
| tables.md | Position, A GC Middle: Outside | 457 | 457 | yes |
| tables.md | Position, A GC Middle: Other-rate | 0.251641 | 0.251641 | yes |
| tables.md | Position, A GC Middle: Overall | 0.277778 | 0.277778 | yes |
| tables.md | Position, A GC Middle: MH | 1.395084 | 1.395084 | yes |
| tables.md | Position, A GC Middle: Low | 1.097432 | 1.097432 | yes |
| tables.md | Position, A GC Middle: High | 1.781787 | 1.781787 | yes |
| tables.md | Position, A GC Middle: Empty | 0 | 0 | yes |
| tables.md | Position, A GC Final: Marked | 49 | 49 | yes |
| tables.md | Position, A GC Final: Inside | 224 | 224 | yes |
| tables.md | Position, A GC Final: Rate | 0.218750 | 0.218750 | yes |
| tables.md | Position, A GC Final: Other-marked | 381 | 381 | yes |
| tables.md | Position, A GC Final: Outside | 1324 | 1324 | yes |
| tables.md | Position, A GC Final: Other-rate | 0.287764 | 0.287764 | yes |
| tables.md | Position, A GC Final: Overall | 0.277778 | 0.277778 | yes |
| tables.md | Position, A GC Final: MH | 0.612345 | 0.612345 | yes |
| tables.md | Position, A GC Final: Low | 0.420885 | 0.420885 | yes |
| tables.md | Position, A GC Final: High | 0.864231 | 0.864231 | yes |
| tables.md | Position, A GC Final: Empty | 0 | 0 | yes |
| tables.md | Position, A GC Drawing: Marked | 121 | 121 | yes |
| tables.md | Position, A GC Drawing: Inside | 428 | 428 | yes |
| tables.md | Position, A GC Drawing: Rate | 0.282710 | 0.282710 | yes |
| tables.md | Position, A GC Drawing: Other-marked | 309 | 309 | yes |
| tables.md | Position, A GC Drawing: Outside | 1120 | 1120 | yes |
| tables.md | Position, A GC Drawing: Other-rate | 0.275893 | 0.275893 | yes |
| tables.md | Position, A GC Drawing: Overall | 0.277778 | 0.277778 | yes |
| tables.md | Position, A GC Drawing: MH | 1.300042 | 1.300042 | yes |
| tables.md | Position, A GC Drawing: Low | 0.875819 | 0.875819 | yes |
| tables.md | Position, A GC Drawing: High | 1.953651 | 1.953651 | yes |
| tables.md | Position, A GC Drawing: Empty | 0 | 0 | yes |
| tables.md | Position, B ZL First: Marked | 231 | 231 | yes |
| tables.md | Position, B ZL First: Inside | 476 | 476 | yes |
| tables.md | Position, B ZL First: Rate | 0.485294 | 0.485294 | yes |
| tables.md | Position, B ZL First: Other-marked | 873 | 873 | yes |
| tables.md | Position, B ZL First: Outside | 1976 | 1976 | yes |
| tables.md | Position, B ZL First: Other-rate | 0.441802 | 0.441802 | yes |
| tables.md | Position, B ZL First: Overall | 0.450245 | 0.450245 | yes |
| tables.md | Position, B ZL First: MH | 1.148244 | 1.148244 | yes |
| tables.md | Position, B ZL First: Low | 0.930670 | 0.930670 | yes |
| tables.md | Position, B ZL First: High | 1.425031 | 1.425031 | yes |
| tables.md | Position, B ZL First: Empty | 0 | 0 | yes |
| tables.md | Position, B ZL Middle: Marked | 711 | 711 | yes |
| tables.md | Position, B ZL Middle: Inside | 1504 | 1504 | yes |
| tables.md | Position, B ZL Middle: Rate | 0.472739 | 0.472739 | yes |
| tables.md | Position, B ZL Middle: Other-marked | 393 | 393 | yes |
| tables.md | Position, B ZL Middle: Outside | 948 | 948 | yes |
| tables.md | Position, B ZL Middle: Other-rate | 0.414557 | 0.414557 | yes |
| tables.md | Position, B ZL Middle: Overall | 0.450245 | 0.450245 | yes |
| tables.md | Position, B ZL Middle: MH | 1.393242 | 1.393242 | yes |
| tables.md | Position, B ZL Middle: Low | 1.163335 | 1.163335 | yes |
| tables.md | Position, B ZL Middle: High | 1.694348 | 1.694348 | yes |
| tables.md | Position, B ZL Middle: Empty | 0 | 0 | yes |
| tables.md | Position, B ZL Final: Marked | 163 | 163 | yes |
| tables.md | Position, B ZL Final: Inside | 473 | 473 | yes |
| tables.md | Position, B ZL Final: Rate | 0.344609 | 0.344609 | yes |
| tables.md | Position, B ZL Final: Other-marked | 941 | 941 | yes |
| tables.md | Position, B ZL Final: Outside | 1979 | 1979 | yes |
| tables.md | Position, B ZL Final: Other-rate | 0.475493 | 0.475493 | yes |
| tables.md | Position, B ZL Final: Overall | 0.450245 | 0.450245 | yes |
| tables.md | Position, B ZL Final: MH | 0.539503 | 0.539503 | yes |
| tables.md | Position, B ZL Final: Low | 0.428562 | 0.428562 | yes |
| tables.md | Position, B ZL Final: High | 0.653302 | 0.653302 | yes |
| tables.md | Position, B ZL Final: Empty | 0 | 0 | yes |
| tables.md | Position, B ZL Drawing: Marked | 83 | 83 | yes |
| tables.md | Position, B ZL Drawing: Inside | 177 | 177 | yes |
| tables.md | Position, B ZL Drawing: Rate | 0.468927 | 0.468927 | yes |
| tables.md | Position, B ZL Drawing: Other-marked | 1021 | 1021 | yes |
| tables.md | Position, B ZL Drawing: Outside | 2275 | 2275 | yes |
| tables.md | Position, B ZL Drawing: Other-rate | 0.448791 | 0.448791 | yes |
| tables.md | Position, B ZL Drawing: Overall | 0.450245 | 0.450245 | yes |
| tables.md | Position, B ZL Drawing: MH | 1.119788 | 1.119788 | yes |
| tables.md | Position, B ZL Drawing: Low | 0.680627 | 0.680627 | yes |
| tables.md | Position, B ZL Drawing: High | 2.038882 | 2.038882 | yes |
| tables.md | Position, B ZL Drawing: Empty | 0 | 0 | yes |
| tables.md | Position, B GC First: Marked | 221 | 221 | yes |
| tables.md | Position, B GC First: Inside | 514 | 514 | yes |
| tables.md | Position, B GC First: Rate | 0.429961 | 0.429961 | yes |
| tables.md | Position, B GC First: Other-marked | 778 | 778 | yes |
| tables.md | Position, B GC First: Outside | 1936 | 1936 | yes |
| tables.md | Position, B GC First: Other-rate | 0.401860 | 0.401860 | yes |
| tables.md | Position, B GC First: Overall | 0.407755 | 0.407755 | yes |
| tables.md | Position, B GC First: MH | 0.850108 | 0.850108 | yes |
| tables.md | Position, B GC First: Low | 0.696718 | 0.696718 | yes |
| tables.md | Position, B GC First: High | 1.032877 | 1.032877 | yes |
| tables.md | Position, B GC First: Empty | 0 | 0 | yes |
| tables.md | Position, B GC Middle: Marked | 578 | 578 | yes |
| tables.md | Position, B GC Middle: Inside | 1428 | 1428 | yes |
| tables.md | Position, B GC Middle: Rate | 0.404762 | 0.404762 | yes |
| tables.md | Position, B GC Middle: Other-marked | 421 | 421 | yes |
| tables.md | Position, B GC Middle: Outside | 1022 | 1022 | yes |
| tables.md | Position, B GC Middle: Other-rate | 0.411937 | 0.411937 | yes |
| tables.md | Position, B GC Middle: Overall | 0.407755 | 0.407755 | yes |
| tables.md | Position, B GC Middle: MH | 1.510055 | 1.510055 | yes |
| tables.md | Position, B GC Middle: Low | 1.275490 | 1.275490 | yes |
| tables.md | Position, B GC Middle: High | 1.825779 | 1.825779 | yes |
| tables.md | Position, B GC Middle: Empty | 0 | 0 | yes |
| tables.md | Position, B GC Final: Marked | 201 | 201 | yes |
| tables.md | Position, B GC Final: Inside | 511 | 511 | yes |
| tables.md | Position, B GC Final: Rate | 0.393346 | 0.393346 | yes |
| tables.md | Position, B GC Final: Other-marked | 798 | 798 | yes |
| tables.md | Position, B GC Final: Outside | 1939 | 1939 | yes |
| tables.md | Position, B GC Final: Other-rate | 0.411552 | 0.411552 | yes |
| tables.md | Position, B GC Final: Overall | 0.407755 | 0.407755 | yes |
| tables.md | Position, B GC Final: MH | 0.677371 | 0.677371 | yes |
| tables.md | Position, B GC Final: Low | 0.546560 | 0.546560 | yes |
| tables.md | Position, B GC Final: High | 0.816335 | 0.816335 | yes |
| tables.md | Position, B GC Final: Empty | 0 | 0 | yes |
| tables.md | Position, B GC Drawing: Marked | 58 | 58 | yes |
| tables.md | Position, B GC Drawing: Inside | 177 | 177 | yes |
| tables.md | Position, B GC Drawing: Rate | 0.327684 | 0.327684 | yes |
| tables.md | Position, B GC Drawing: Other-marked | 941 | 941 | yes |
| tables.md | Position, B GC Drawing: Outside | 2273 | 2273 | yes |
| tables.md | Position, B GC Drawing: Other-rate | 0.413990 | 0.413990 | yes |
| tables.md | Position, B GC Drawing: Overall | 0.407755 | 0.407755 | yes |
| tables.md | Position, B GC Drawing: MH | 1.134453 | 1.134453 | yes |
| tables.md | Position, B GC Drawing: Low | 0.670556 | 0.670556 | yes |
| tables.md | Position, B GC Drawing: High | 1.735727 | 1.735727 | yes |
| tables.md | Position, B GC Drawing: Empty | 0 | 0 | yes |
| tables.md | Position, H1 ZL First: Marked | 94 | 94 | yes |
| tables.md | Position, H1 ZL First: Inside | 227 | 227 | yes |
| tables.md | Position, H1 ZL First: Rate | 0.414097 | 0.414097 | yes |
| tables.md | Position, H1 ZL First: Other-marked | 424 | 424 | yes |
| tables.md | Position, H1 ZL First: Outside | 1242 | 1242 | yes |
| tables.md | Position, H1 ZL First: Other-rate | 0.341385 | 0.341385 | yes |
| tables.md | Position, H1 ZL First: Overall | 0.352621 | 0.352621 | yes |
| tables.md | Position, H1 ZL First: MH | 1.181162 | 1.181162 | yes |
| tables.md | Position, H1 ZL First: Low | 0.881579 | 0.881579 | yes |
| tables.md | Position, H1 ZL First: High | 1.596983 | 1.596983 | yes |
| tables.md | Position, H1 ZL First: Empty | 0 | 0 | yes |
| tables.md | Position, H1 ZL Middle: Marked | 354 | 354 | yes |
| tables.md | Position, H1 ZL Middle: Inside | 1022 | 1022 | yes |
| tables.md | Position, H1 ZL Middle: Rate | 0.346380 | 0.346380 | yes |
| tables.md | Position, H1 ZL Middle: Other-marked | 164 | 164 | yes |
| tables.md | Position, H1 ZL Middle: Outside | 447 | 447 | yes |
| tables.md | Position, H1 ZL Middle: Other-rate | 0.366890 | 0.366890 | yes |
| tables.md | Position, H1 ZL Middle: Overall | 0.352621 | 0.352621 | yes |
| tables.md | Position, H1 ZL Middle: MH | 1.130098 | 1.130098 | yes |
| tables.md | Position, H1 ZL Middle: Low | 0.887219 | 0.887219 | yes |
| tables.md | Position, H1 ZL Middle: High | 1.449703 | 1.449703 | yes |
| tables.md | Position, H1 ZL Middle: Empty | 0 | 0 | yes |
| tables.md | Position, H1 ZL Final: Marked | 70 | 70 | yes |
| tables.md | Position, H1 ZL Final: Inside | 220 | 220 | yes |
| tables.md | Position, H1 ZL Final: Rate | 0.318182 | 0.318182 | yes |
| tables.md | Position, H1 ZL Final: Other-marked | 448 | 448 | yes |
| tables.md | Position, H1 ZL Final: Outside | 1249 | 1249 | yes |
| tables.md | Position, H1 ZL Final: Other-rate | 0.358687 | 0.358687 | yes |
| tables.md | Position, H1 ZL Final: Overall | 0.352621 | 0.352621 | yes |
| tables.md | Position, H1 ZL Final: MH | 0.688215 | 0.688215 | yes |
| tables.md | Position, H1 ZL Final: Low | 0.496102 | 0.496102 | yes |
| tables.md | Position, H1 ZL Final: High | 0.929792 | 0.929792 | yes |
| tables.md | Position, H1 ZL Final: Empty | 0 | 0 | yes |
| tables.md | Position, H1 ZL Drawing: Marked | 154 | 154 | yes |
| tables.md | Position, H1 ZL Drawing: Inside | 428 | 428 | yes |
| tables.md | Position, H1 ZL Drawing: Rate | 0.359813 | 0.359813 | yes |
| tables.md | Position, H1 ZL Drawing: Other-marked | 364 | 364 | yes |
| tables.md | Position, H1 ZL Drawing: Outside | 1041 | 1041 | yes |
| tables.md | Position, H1 ZL Drawing: Other-rate | 0.349664 | 0.349664 | yes |
| tables.md | Position, H1 ZL Drawing: Overall | 0.352621 | 0.352621 | yes |
| tables.md | Position, H1 ZL Drawing: MH | 0.917148 | 0.917148 | yes |
| tables.md | Position, H1 ZL Drawing: Low | 0.623967 | 0.623967 | yes |
| tables.md | Position, H1 ZL Drawing: High | 1.351021 | 1.351021 | yes |
| tables.md | Position, H1 ZL Drawing: Empty | 0 | 0 | yes |
| tables.md | Position, H1 GC First: Marked | 65 | 65 | yes |
| tables.md | Position, H1 GC First: Inside | 226 | 226 | yes |
| tables.md | Position, H1 GC First: Rate | 0.287611 | 0.287611 | yes |
| tables.md | Position, H1 GC First: Other-marked | 338 | 338 | yes |
| tables.md | Position, H1 GC First: Outside | 1242 | 1242 | yes |
| tables.md | Position, H1 GC First: Other-rate | 0.272142 | 0.272142 | yes |
| tables.md | Position, H1 GC First: Overall | 0.274523 | 0.274523 | yes |
| tables.md | Position, H1 GC First: MH | 0.982970 | 0.982970 | yes |
| tables.md | Position, H1 GC First: Low | 0.710965 | 0.710965 | yes |
| tables.md | Position, H1 GC First: High | 1.337245 | 1.337245 | yes |
| tables.md | Position, H1 GC First: Empty | 0 | 0 | yes |
| tables.md | Position, H1 GC Middle: Marked | 291 | 291 | yes |
| tables.md | Position, H1 GC Middle: Inside | 1025 | 1025 | yes |
| tables.md | Position, H1 GC Middle: Rate | 0.283902 | 0.283902 | yes |
| tables.md | Position, H1 GC Middle: Other-marked | 112 | 112 | yes |
| tables.md | Position, H1 GC Middle: Outside | 443 | 443 | yes |
| tables.md | Position, H1 GC Middle: Other-rate | 0.252822 | 0.252822 | yes |
| tables.md | Position, H1 GC Middle: Overall | 0.274523 | 0.274523 | yes |
| tables.md | Position, H1 GC Middle: MH | 1.371729 | 1.371729 | yes |
| tables.md | Position, H1 GC Middle: Low | 1.065730 | 1.065730 | yes |
| tables.md | Position, H1 GC Middle: High | 1.773493 | 1.773493 | yes |
| tables.md | Position, H1 GC Middle: Empty | 0 | 0 | yes |
| tables.md | Position, H1 GC Final: Marked | 47 | 47 | yes |
| tables.md | Position, H1 GC Final: Inside | 217 | 217 | yes |
| tables.md | Position, H1 GC Final: Rate | 0.216590 | 0.216590 | yes |
| tables.md | Position, H1 GC Final: Other-marked | 356 | 356 | yes |
| tables.md | Position, H1 GC Final: Outside | 1251 | 1251 | yes |
| tables.md | Position, H1 GC Final: Other-rate | 0.284572 | 0.284572 | yes |
| tables.md | Position, H1 GC Final: Overall | 0.274523 | 0.274523 | yes |
| tables.md | Position, H1 GC Final: MH | 0.605745 | 0.605745 | yes |
| tables.md | Position, H1 GC Final: Low | 0.414592 | 0.414592 | yes |
| tables.md | Position, H1 GC Final: High | 0.861448 | 0.861448 | yes |
| tables.md | Position, H1 GC Final: Empty | 0 | 0 | yes |
| tables.md | Position, H1 GC Drawing: Marked | 121 | 121 | yes |
| tables.md | Position, H1 GC Drawing: Inside | 428 | 428 | yes |
| tables.md | Position, H1 GC Drawing: Rate | 0.282710 | 0.282710 | yes |
| tables.md | Position, H1 GC Drawing: Other-marked | 282 | 282 | yes |
| tables.md | Position, H1 GC Drawing: Outside | 1040 | 1040 | yes |
| tables.md | Position, H1 GC Drawing: Other-rate | 0.271154 | 0.271154 | yes |
| tables.md | Position, H1 GC Drawing: Overall | 0.274523 | 0.274523 | yes |
| tables.md | Position, H1 GC Drawing: MH | 1.300042 | 1.300042 | yes |
| tables.md | Position, H1 GC Drawing: Low | 0.880357 | 0.880357 | yes |
| tables.md | Position, H1 GC Drawing: High | 1.918263 | 1.918263 | yes |
| tables.md | Position, H1 GC Drawing: Empty | 0 | 0 | yes |
| tables.md | Position, H2 ZL First: Marked | 81 | 81 | yes |
| tables.md | Position, H2 ZL First: Inside | 162 | 162 | yes |
| tables.md | Position, H2 ZL First: Rate | 0.500000 | 0.500000 | yes |
| tables.md | Position, H2 ZL First: Other-marked | 438 | 438 | yes |
| tables.md | Position, H2 ZL First: Outside | 1052 | 1052 | yes |
| tables.md | Position, H2 ZL First: Other-rate | 0.416350 | 0.416350 | yes |
| tables.md | Position, H2 ZL First: Overall | 0.427512 | 0.427512 | yes |
| tables.md | Position, H2 ZL First: MH | 1.383374 | 1.383374 | yes |
| tables.md | Position, H2 ZL First: Low | 0.912177 | 0.912177 | yes |
| tables.md | Position, H2 ZL First: High | 2.123940 | 2.123940 | yes |
| tables.md | Position, H2 ZL First: Empty | 0 | 0 | yes |
| tables.md | Position, H2 ZL Middle: Marked | 392 | 392 | yes |
| tables.md | Position, H2 ZL Middle: Inside | 893 | 893 | yes |
| tables.md | Position, H2 ZL Middle: Rate | 0.438970 | 0.438970 | yes |
| tables.md | Position, H2 ZL Middle: Other-marked | 127 | 127 | yes |
| tables.md | Position, H2 ZL Middle: Outside | 321 | 321 | yes |
| tables.md | Position, H2 ZL Middle: Other-rate | 0.395639 | 0.395639 | yes |
| tables.md | Position, H2 ZL Middle: Overall | 0.427512 | 0.427512 | yes |
| tables.md | Position, H2 ZL Middle: MH | 1.235771 | 1.235771 | yes |
| tables.md | Position, H2 ZL Middle: Low | 0.908422 | 0.908422 | yes |
| tables.md | Position, H2 ZL Middle: High | 1.722077 | 1.722077 | yes |
| tables.md | Position, H2 ZL Middle: Empty | 0 | 0 | yes |
| tables.md | Position, H2 ZL Final: Marked | 47 | 47 | yes |
| tables.md | Position, H2 ZL Final: Inside | 160 | 160 | yes |
| tables.md | Position, H2 ZL Final: Rate | 0.293750 | 0.293750 | yes |
| tables.md | Position, H2 ZL Final: Other-marked | 472 | 472 | yes |
| tables.md | Position, H2 ZL Final: Outside | 1054 | 1054 | yes |
| tables.md | Position, H2 ZL Final: Other-rate | 0.447818 | 0.447818 | yes |
| tables.md | Position, H2 ZL Final: Overall | 0.427512 | 0.427512 | yes |
| tables.md | Position, H2 ZL Final: MH | 0.503599 | 0.503599 | yes |
| tables.md | Position, H2 ZL Final: Low | 0.311682 | 0.311682 | yes |
| tables.md | Position, H2 ZL Final: High | 0.765287 | 0.765287 | yes |
| tables.md | Position, H2 ZL Final: Empty | 0 | 0 | yes |
| tables.md | Position, H2 ZL Drawing: Marked | 59 | 59 | yes |
| tables.md | Position, H2 ZL Drawing: Inside | 130 | 130 | yes |
| tables.md | Position, H2 ZL Drawing: Rate | 0.453846 | 0.453846 | yes |
| tables.md | Position, H2 ZL Drawing: Other-marked | 460 | 460 | yes |
| tables.md | Position, H2 ZL Drawing: Outside | 1084 | 1084 | yes |
| tables.md | Position, H2 ZL Drawing: Other-rate | 0.424354 | 0.424354 | yes |
| tables.md | Position, H2 ZL Drawing: Overall | 0.427512 | 0.427512 | yes |
| tables.md | Position, H2 ZL Drawing: MH | 1.034567 | 1.034567 | yes |
| tables.md | Position, H2 ZL Drawing: Low | 0.575875 | 0.575875 | yes |
| tables.md | Position, H2 ZL Drawing: High | 1.888162 | 1.888162 | yes |
| tables.md | Position, H2 ZL Drawing: Empty | 0 | 0 | yes |
| tables.md | Position, H2 GC First: Marked | 43 | 43 | yes |
| tables.md | Position, H2 GC First: Inside | 164 | 164 | yes |
| tables.md | Position, H2 GC First: Rate | 0.262195 | 0.262195 | yes |
| tables.md | Position, H2 GC First: Other-marked | 320 | 320 | yes |
| tables.md | Position, H2 GC First: Outside | 1048 | 1048 | yes |
| tables.md | Position, H2 GC First: Other-rate | 0.305344 | 0.305344 | yes |
| tables.md | Position, H2 GC First: Overall | 0.299505 | 0.299505 | yes |
| tables.md | Position, H2 GC First: MH | 0.775482 | 0.775482 | yes |
| tables.md | Position, H2 GC First: Low | 0.547398 | 0.547398 | yes |
| tables.md | Position, H2 GC First: High | 1.057907 | 1.057907 | yes |
| tables.md | Position, H2 GC First: Empty | 0 | 0 | yes |
| tables.md | Position, H2 GC Middle: Marked | 284 | 284 | yes |
| tables.md | Position, H2 GC Middle: Inside | 887 | 887 | yes |
| tables.md | Position, H2 GC Middle: Rate | 0.320180 | 0.320180 | yes |
| tables.md | Position, H2 GC Middle: Other-marked | 79 | 79 | yes |
| tables.md | Position, H2 GC Middle: Outside | 325 | 325 | yes |
| tables.md | Position, H2 GC Middle: Other-rate | 0.243077 | 0.243077 | yes |
| tables.md | Position, H2 GC Middle: Overall | 0.299505 | 0.299505 | yes |
| tables.md | Position, H2 GC Middle: MH | 1.562266 | 1.562266 | yes |
| tables.md | Position, H2 GC Middle: Low | 1.184262 | 1.184262 | yes |
| tables.md | Position, H2 GC Middle: High | 2.149089 | 2.149089 | yes |
| tables.md | Position, H2 GC Middle: Empty | 0 | 0 | yes |
| tables.md | Position, H2 GC Final: Marked | 36 | 36 | yes |
| tables.md | Position, H2 GC Final: Inside | 162 | 162 | yes |
| tables.md | Position, H2 GC Final: Rate | 0.222222 | 0.222222 | yes |
| tables.md | Position, H2 GC Final: Other-marked | 327 | 327 | yes |
| tables.md | Position, H2 GC Final: Outside | 1050 | 1050 | yes |
| tables.md | Position, H2 GC Final: Other-rate | 0.311429 | 0.311429 | yes |
| tables.md | Position, H2 GC Final: Overall | 0.299505 | 0.299505 | yes |
| tables.md | Position, H2 GC Final: MH | 0.605477 | 0.605477 | yes |
| tables.md | Position, H2 GC Final: Low | 0.363537 | 0.363537 | yes |
| tables.md | Position, H2 GC Final: High | 0.898823 | 0.898823 | yes |
| tables.md | Position, H2 GC Final: Empty | 0 | 0 | yes |
| tables.md | Position, H2 GC Drawing: Marked | 45 | 45 | yes |
| tables.md | Position, H2 GC Drawing: Inside | 130 | 130 | yes |
| tables.md | Position, H2 GC Drawing: Rate | 0.346154 | 0.346154 | yes |
| tables.md | Position, H2 GC Drawing: Other-marked | 318 | 318 | yes |
| tables.md | Position, H2 GC Drawing: Outside | 1082 | 1082 | yes |
| tables.md | Position, H2 GC Drawing: Other-rate | 0.293900 | 0.293900 | yes |
| tables.md | Position, H2 GC Drawing: Overall | 0.299505 | 0.299505 | yes |
| tables.md | Position, H2 GC Drawing: MH | 1.546350 | 1.546350 | yes |
| tables.md | Position, H2 GC Drawing: Low | 1.044806 | 1.044806 | yes |
| tables.md | Position, H2 GC Drawing: High | 2.373606 | 2.373606 | yes |
| tables.md | Position, H2 GC Drawing: Empty | 0 | 0 | yes |
| tables.md | Position, H3 ZL First: Marked | 144 | 144 | yes |
| tables.md | Position, H3 ZL First: Inside | 294 | 294 | yes |
| tables.md | Position, H3 ZL First: Rate | 0.489796 | 0.489796 | yes |
| tables.md | Position, H3 ZL First: Other-marked | 422 | 422 | yes |
| tables.md | Position, H3 ZL First: Outside | 891 | 891 | yes |
| tables.md | Position, H3 ZL First: Other-rate | 0.473625 | 0.473625 | yes |
| tables.md | Position, H3 ZL First: Overall | 0.477637 | 0.477637 | yes |
| tables.md | Position, H3 ZL First: MH | 1.082094 | 1.082094 | yes |
| tables.md | Position, H3 ZL First: Low | 0.835155 | 0.835155 | yes |
| tables.md | Position, H3 ZL First: High | 1.357434 | 1.357434 | yes |
| tables.md | Position, H3 ZL First: Empty | 0 | 0 | yes |
| tables.md | Position, H3 ZL Middle: Marked | 314 | 314 | yes |
| tables.md | Position, H3 ZL Middle: Inside | 598 | 598 | yes |
| tables.md | Position, H3 ZL Middle: Rate | 0.525084 | 0.525084 | yes |
| tables.md | Position, H3 ZL Middle: Other-marked | 252 | 252 | yes |
| tables.md | Position, H3 ZL Middle: Outside | 587 | 587 | yes |
| tables.md | Position, H3 ZL Middle: Other-rate | 0.429302 | 0.429302 | yes |
| tables.md | Position, H3 ZL Middle: Overall | 0.477637 | 0.477637 | yes |
| tables.md | Position, H3 ZL Middle: MH | 1.494845 | 1.494845 | yes |
| tables.md | Position, H3 ZL Middle: Low | 1.228610 | 1.228610 | yes |
| tables.md | Position, H3 ZL Middle: High | 1.865216 | 1.865216 | yes |
| tables.md | Position, H3 ZL Middle: Empty | 0 | 0 | yes |
| tables.md | Position, H3 ZL Final: Marked | 108 | 108 | yes |
| tables.md | Position, H3 ZL Final: Inside | 293 | 293 | yes |
| tables.md | Position, H3 ZL Final: Rate | 0.368601 | 0.368601 | yes |
| tables.md | Position, H3 ZL Final: Other-marked | 458 | 458 | yes |
| tables.md | Position, H3 ZL Final: Outside | 892 | 892 | yes |
| tables.md | Position, H3 ZL Final: Other-rate | 0.513453 | 0.513453 | yes |
| tables.md | Position, H3 ZL Final: Overall | 0.477637 | 0.477637 | yes |
| tables.md | Position, H3 ZL Final: MH | 0.548592 | 0.548592 | yes |
| tables.md | Position, H3 ZL Final: Low | 0.459770 | 0.459770 | yes |
| tables.md | Position, H3 ZL Final: High | 0.646453 | 0.646453 | yes |
| tables.md | Position, H3 ZL Final: Empty | 0 | 0 | yes |
| tables.md | Position, H3 ZL Drawing: Marked | 13 | 13 | yes |
| tables.md | Position, H3 ZL Drawing: Inside | 22 | 22 | yes |
| tables.md | Position, H3 ZL Drawing: Rate | 0.590909 | 0.590909 | yes |
| tables.md | Position, H3 ZL Drawing: Other-marked | 553 | 553 | yes |
| tables.md | Position, H3 ZL Drawing: Outside | 1163 | 1163 | yes |
| tables.md | Position, H3 ZL Drawing: Other-rate | 0.475494 | 0.475494 | yes |
| tables.md | Position, H3 ZL Drawing: Overall | 0.477637 | 0.477637 | yes |
| tables.md | Position, H3 ZL Drawing: MH | 3.341463 | 3.341463 | yes |
| tables.md | Position, H3 ZL Drawing: Low | 0.666667 | 0.666667 | yes |
| tables.md | Position, H3 ZL Drawing: High | ∞ | ∞ | yes |
| tables.md | Position, H3 ZL Drawing: Empty | 81 | 81 | yes |
| tables.md | Position, H3 GC First: Marked | 166 | 166 | yes |
| tables.md | Position, H3 GC First: Inside | 330 | 330 | yes |
| tables.md | Position, H3 GC First: Rate | 0.503030 | 0.503030 | yes |
| tables.md | Position, H3 GC First: Other-marked | 448 | 448 | yes |
| tables.md | Position, H3 GC First: Outside | 855 | 855 | yes |
| tables.md | Position, H3 GC First: Other-rate | 0.523977 | 0.523977 | yes |
| tables.md | Position, H3 GC First: Overall | 0.518143 | 0.518143 | yes |
| tables.md | Position, H3 GC First: MH | 0.834053 | 0.834053 | yes |
| tables.md | Position, H3 GC First: Low | 0.650463 | 0.650463 | yes |
| tables.md | Position, H3 GC First: High | 1.058422 | 1.058422 | yes |
| tables.md | Position, H3 GC First: Empty | 0 | 0 | yes |
| tables.md | Position, H3 GC Middle: Marked | 292 | 292 | yes |
| tables.md | Position, H3 GC Middle: Inside | 528 | 528 | yes |
| tables.md | Position, H3 GC Middle: Rate | 0.553030 | 0.553030 | yes |
| tables.md | Position, H3 GC Middle: Other-marked | 322 | 322 | yes |
| tables.md | Position, H3 GC Middle: Outside | 657 | 657 | yes |
| tables.md | Position, H3 GC Middle: Other-rate | 0.490107 | 0.490107 | yes |
| tables.md | Position, H3 GC Middle: Overall | 0.518143 | 0.518143 | yes |
| tables.md | Position, H3 GC Middle: MH | 1.561610 | 1.561610 | yes |
| tables.md | Position, H3 GC Middle: Low | 1.304271 | 1.304271 | yes |
| tables.md | Position, H3 GC Middle: High | 1.950029 | 1.950029 | yes |
| tables.md | Position, H3 GC Middle: Empty | 0 | 0 | yes |
| tables.md | Position, H3 GC Final: Marked | 157 | 157 | yes |
| tables.md | Position, H3 GC Final: Inside | 329 | 329 | yes |
| tables.md | Position, H3 GC Final: Rate | 0.477204 | 0.477204 | yes |
| tables.md | Position, H3 GC Final: Other-marked | 457 | 457 | yes |
| tables.md | Position, H3 GC Final: Outside | 856 | 856 | yes |
| tables.md | Position, H3 GC Final: Other-rate | 0.533879 | 0.533879 | yes |
| tables.md | Position, H3 GC Final: Overall | 0.518143 | 0.518143 | yes |
| tables.md | Position, H3 GC Final: MH | 0.714423 | 0.714423 | yes |
| tables.md | Position, H3 GC Final: Low | 0.567089 | 0.567089 | yes |
| tables.md | Position, H3 GC Final: High | 0.880888 | 0.880888 | yes |
| tables.md | Position, H3 GC Final: Empty | 0 | 0 | yes |
| tables.md | Position, H3 GC Drawing: Marked | 5 | 5 | yes |
| tables.md | Position, H3 GC Drawing: Inside | 22 | 22 | yes |
| tables.md | Position, H3 GC Drawing: Rate | 0.227273 | 0.227273 | yes |
| tables.md | Position, H3 GC Drawing: Other-marked | 609 | 609 | yes |
| tables.md | Position, H3 GC Drawing: Outside | 1163 | 1163 | yes |
| tables.md | Position, H3 GC Drawing: Other-rate | 0.523646 | 0.523646 | yes |
| tables.md | Position, H3 GC Drawing: Overall | 0.518143 | 0.518143 | yes |
| tables.md | Position, H3 GC Drawing: MH | 0.135922 | 0.135922 | yes |
| tables.md | Position, H3 GC Drawing: Low | 0.000000 | 0.000000 | yes |
| tables.md | Position, H3 GC Drawing: High | 0.666667 | 0.666667 | yes |
| tables.md | Position, H3 GC Drawing: Empty | 81 | 81 | yes |
| README.md | All ZL: At-least-two | 524 | 524 | yes |
| README.md | All ZL: Mean | 497.14 | 497.14 | yes |
| README.md | All ZL: Ratio | 1.054 | 1.054 | yes |
| README.md | All ZL: Low | 1.009 | 1.009 | yes |
| README.md | All ZL: High | 1.102 | 1.102 | yes |
| README.md | All GC: At-least-two | 522 | 522 | yes |
| README.md | All GC: Mean | 450.93 | 450.93 | yes |
| README.md | All GC: Ratio | 1.158 | 1.158 | yes |
| README.md | All GC: Low | 1.090 | 1.090 | yes |
| README.md | All GC: High | 1.240 | 1.240 | yes |
| README.md | A ZL: At-least-two | 169 | 169 | yes |
| README.md | A ZL: Mean | 149.73 | 149.73 | yes |
| README.md | A ZL: Ratio | 1.129 | 1.129 | yes |
| README.md | A ZL: Low | 1.037 | 1.037 | yes |
| README.md | A ZL: High | 1.236 | 1.236 | yes |
| README.md | A GC: At-least-two | 130 | 130 | yes |
| README.md | A GC: Mean | 92.11 | 92.11 | yes |
| README.md | A GC: Ratio | 1.411 | 1.411 | yes |
| README.md | A GC: Low | 1.255 | 1.255 | yes |
| README.md | A GC: High | 1.579 | 1.579 | yes |
| README.md | B ZL: At-least-two | 352 | 352 | yes |
| README.md | B ZL: Mean | 345.16 | 345.16 | yes |
| README.md | B ZL: Ratio | 1.020 | 1.020 | yes |
| README.md | B ZL: Low | .970 | .970 | yes |
| README.md | B ZL: High | 1.074 | 1.074 | yes |
| README.md | B GC: At-least-two | 384 | 384 | yes |
| README.md | B GC: Mean | 354.17 | 354.17 | yes |
| README.md | B GC: Ratio | 1.084 | 1.084 | yes |
| README.md | B GC: Low | 1.023 | 1.023 | yes |
| README.md | B GC: High | 1.169 | 1.169 | yes |
| README.md | All same line: Lines | 4086 | 4086 | yes |
| README.md | All same line: Both | 821 | 821 | yes |
| README.md | All same line: Expected-both | 642.28 | 642.28 | yes |
| README.md | All same line: GC-if-ZL % | 48.93 | 48.93 | yes |
| README.md | All same line: GC-if-plain % | 25.96 | 25.96 | yes |
| README.md | All same line: MH | 2.515 | 2.515 | yes |
| README.md | All same line: Low | 2.165 | 2.165 | yes |
| README.md | All same line: High | 2.944 | 2.944 | yes |
| README.md | A same line: Lines | 1546 | 1546 | yes |
| README.md | A same line: Both | 241 | 241 | yes |
| README.md | A same line: Expected-both | 173.11 | 173.11 | yes |
| README.md | A same line: GC-if-ZL % | 43.19 | 43.19 | yes |
| README.md | A same line: GC-if-plain % | 19.13 | 19.13 | yes |
| README.md | A same line: MH | 2.936 | 2.936 | yes |
| README.md | A same line: Low | 2.289 | 2.289 | yes |
| README.md | A same line: High | 3.739 | 3.739 | yes |
| README.md | B same line: Lines | 2450 | 2450 | yes |
| README.md | B same line: Both | 573 | 573 | yes |
| README.md | B same line: Expected-both | 464.61 | 464.61 | yes |
| README.md | B same line: GC-if-ZL % | 51.95 | 51.95 | yes |
| README.md | B same line: GC-if-plain % | 31.63 | 31.63 | yes |
| README.md | B same line: MH | 2.321 | 2.321 | yes |
| README.md | B same line: Low | 1.895 | 1.895 | yes |
| README.md | B same line: High | 2.857 | 2.857 | yes |
| README.md | First: ZL marked % | 44.78 | 44.78 | yes |
| README.md | First: ZL MH | 1.133 | 1.133 | yes |
| README.md | First: ZL Low | .963 | .963 | yes |
| README.md | First: ZL High | 1.342 | 1.342 | yes |
| README.md | First: GC marked % | 37.50 | 37.50 | yes |
| README.md | First: GC MH | .885 | .885 | yes |
| README.md | First: GC Low | .755 | .755 | yes |
| README.md | First: GC High | 1.034 | 1.034 | yes |
| README.md | Middle: ZL marked % | 42.21 | 42.21 | yes |
| README.md | Middle: ZL MH | 1.305 | 1.305 | yes |
| README.md | Middle: ZL Low | 1.123 | 1.123 | yes |
| README.md | Middle: ZL High | 1.511 | 1.511 | yes |
| README.md | Middle: GC marked % | 35.33 | 35.33 | yes |
| README.md | Middle: GC MH | 1.459 | 1.459 | yes |
| README.md | Middle: GC Low | 1.263 | 1.263 | yes |
| README.md | Middle: GC High | 1.680 | 1.680 | yes |
| README.md | Final: ZL marked % | 33.10 | 33.10 | yes |
| README.md | Final: ZL MH | .591 | .591 | yes |
| README.md | Final: ZL Low | .496 | .496 | yes |
| README.md | Final: ZL High | .698 | .698 | yes |
| README.md | Final: GC marked % | 33.20 | 33.20 | yes |
| README.md | Final: GC MH | .660 | .660 | yes |
| README.md | Final: GC Low | .545 | .545 | yes |
| README.md | Final: GC High | .780 | .780 | yes |
| README.md | ZL drawing break: ZL marked % | 39.19 | 39.19 | yes |
| README.md | ZL drawing break: ZL MH | .980 | .980 | yes |
| README.md | ZL drawing break: ZL Low | .715 | .715 | yes |
| README.md | ZL drawing break: ZL High | 1.317 | 1.317 | yes |
| README.md | ZL drawing break: GC marked % | 29.59 | 29.59 | yes |
| README.md | ZL drawing break: GC MH | 1.288 | 1.288 | yes |
| README.md | ZL drawing break: GC Low | .954 | .954 | yes |
| README.md | ZL drawing break: GC High | 1.750 | 1.750 | yes |
| README.md | prose: lines marked in both | 821 | 821 | yes |
| README.md | prose: expected from page rates | 642 | 642 | yes |
| README.md | prose: ZL overall share % | 41.04 | 41.04 | yes |
| README.md | prose: GC overall share % | 35.37 | 35.37 | yes |
| F830 | ZL 524 against 497.1, ratio … #1 | 524 | 524 | yes |
| F830 | ZL 524 against 497.1, ratio … #2 | 497.1 | 497.1 | yes |
| F830 | ZL 524 against 497.1, ratio … #3 | 1.054 | 1.054 | yes |
| F830 | ZL 524 against 497.1, ratio … #4 | 1.009 | 1.009 | yes |
| F830 | ZL 524 against 497.1, ratio … #5 | 1.102 | 1.102 | yes |
| F830 | ZL 524 against 497.1, ratio … #6 | 1.158 | 1.158 | yes |
| F830 | ZL 524 against 497.1, ratio … #7 | 1.090 | 1.090 | yes |
| F830 | ZL 524 against 497.1, ratio … #8 | 1.240 | 1.240 | yes |
| F830 | 821 against 642, page-strati… #1 | 821 | 821 | yes |
| F830 | 821 against 642, page-strati… #2 | 642 | 642 | yes |
| F830 | 821 against 642, page-strati… #3 | 2.52 | 2.51 | NO |
| F830 | 821 against 642, page-strati… #4 | 2.17 | 2.16 | NO |
| F830 | 821 against 642, page-strati… #5 | 2.94 | 2.94 | yes |
| F830 | A: ZL 1.129, GC 1.411; B: ZL… #1 | 1.129 | 1.129 | yes |
| F830 | A: ZL 1.129, GC 1.411; B: ZL… #2 | 1.411 | 1.411 | yes |
| F830 | A: ZL 1.129, GC 1.411; B: ZL… #3 | 1.020 | 1.020 | yes |
| F830 | A: ZL 1.129, GC 1.411; B: ZL… #4 | .970 | .970 | yes |
| F830 | A: ZL 1.129, GC 1.411; B: ZL… #5 | 1.074 | 1.074 | yes |
| F830 | A: ZL 1.129, GC 1.411; B: ZL… #6 | 1.084 | 1.084 | yes |
| F830 | A: ZL 1.129, GC 1.411; B: ZL… #7 | 2.94 | 2.94 | yes |
| F830 | A: ZL 1.129, GC 1.411; B: ZL… #8 | 2.32 | 2.32 | yes |
| F830 | first ZL 1.13 (GC .89), midd… #1 | 1.13 | 1.13 | yes |
| F830 | first ZL 1.13 (GC .89), midd… #2 | .89 | .88 | NO |
| F830 | first ZL 1.13 (GC .89), midd… #3 | 1.31 | 1.31 | yes |
| F830 | first ZL 1.13 (GC .89), midd… #4 | 1.46 | 1.46 | yes |
| F830 | first ZL 1.13 (GC .89), midd… #5 | .59 | .59 | yes |
| F830 | first ZL 1.13 (GC .89), midd… #6 | .66 | .66 | yes |
| F830 | first ZL 1.13 (GC .89), midd… #7 | .98 | .98 | yes |
| F830 | first ZL 1.13 (GC .89), midd… #8 | 1.29 | 1.29 | yes |
| control.txt | line | Synthetic grouping, roles, enumeration, exchange, page weights, odds and decision passed. | Synthetic grouping, roles, enumeration, exchange, page weights, odds and decision passed. | yes |
| t735.svg | marker | All pages · ZL 1.054 [1.009, 1.102] | All pages · ZL 1.054 [1.009, 1.102] | yes |
| t735.svg | marker | All pages · GC 1.158 [1.090, 1.240] | All pages · GC 1.158 [1.090, 1.240] | yes |
| t735.svg | marker | Section A · ZL 1.129 [1.037, 1.236] | Section A · ZL 1.129 [1.037, 1.236] | yes |
| t735.svg | marker | Section A · GC 1.411 [1.255, 1.579] | Section A · GC 1.411 [1.255, 1.579] | yes |
| t735.svg | marker | Section B · ZL 1.020 [0.970, 1.074] | Section B · ZL 1.020 [0.970, 1.074] | yes |
| t735.svg | marker | Section B · GC 1.084 [1.023, 1.169] | Section B · GC 1.084 [1.023, 1.169] | yes |
| t735.svg | marker | Hand 1 · ZL 1.142 [1.049, 1.253] | Hand 1 · ZL 1.142 [1.049, 1.253] | yes |
| t735.svg | marker | Hand 1 · GC 1.413 [1.250, 1.596] | Hand 1 · GC 1.413 [1.250, 1.596] | yes |
| t735.svg | marker | Hand 2 · ZL 1.012 [0.920, 1.104] | Hand 2 · ZL 1.012 [0.920, 1.104] | yes |
| t735.svg | marker | Hand 2 · GC 1.220 [1.078, 1.375] | Hand 2 · GC 1.220 [1.078, 1.375] | yes |
| t735.svg | marker | Hand 3 · ZL 1.013 [0.953, 1.077] | Hand 3 · ZL 1.013 [0.953, 1.077] | yes |
| t735.svg | marker | Hand 3 · GC 1.047 [0.969, 1.138] | Hand 3 · GC 1.047 [0.969, 1.138] | yes |
