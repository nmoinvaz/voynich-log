# T1667 · Line-turn repeats against inner repeats (#1270)

**Verdict: refuted**, under the plan's rule. The upper bound of R is below 1.5
in both transcriptions. A word repeats across the line turn less than 50% more
often than between adjacent words inside the line.

Two things the verdict rests on:

- **The inner null chosen in the plan.** The rule's words also allow a literal
  reading, under which the result is **mixed**.
- **The amended plain-arm bar.** Under the issue's first bar, IT2a would have
  been **control-failed**.

![R with its 95% interval, both transcriptions](turn_ratio.svg)

## Deciding values

R = (turn O/E) / (inner O/E), with a 95% interval over resampled pages.

| Value | ZL3b | IT2a | Bar | Result |
|---|---:|---:|---:|---|
| Latin planted, lower bound above 1 | 20/20 | 20/20 | >= 18 | pass |
| Latin plain, lower bound above 1 (amended) | 1/20 | 1/20 | <= 2 | pass |
| Forecast planted, lower bound above 1 | 200/200 | 200/200 | >= 194 | pass |
| R, lower bound | 0.09 | 0.24 | > 1 for supported | not supported |
| R, upper bound | 1.11 | 1.30 | < 1.5 for refuted | **refuted** |

## The manuscript

| | ZL3b | IT2a |
|---|---:|---:|
| Turn pairs | 3234 | 3262 |
| Turn repeats, observed / expected | 6 / 10.1 | 8 / 9.4 |
| Turn O/E | 0.59 | 0.86 |
| Inner pairs | 22220 | 21889 |
| Inner repeats, observed / expected | 246 / 201.7 | 250 / 197.3 |
| Inner O/E | 1.22 | 1.27 |
| R | 0.49 | 0.68 |

At the inner rate, the turns would hold about 12 repeats (12.3 and 11.8). The
refuting bar of 1.5 is about 18. Both intervals include 1, so this is not
evidence that the scribe avoids repeats at the turn.

## Not deciding

| R [95% interval] | ZL3b | IT2a |
|---|---:|---:|
| Currier A | 0.29 [0.00, 0.78] | 0.52 [0.12, 1.08] |
| Currier B | 0.73 [0.00, 1.96] | 0.91 [0.00, 2.24] |
| Literal inner null | 0.87 [0.17, 1.99] | 1.23 [0.42, 2.38] |

The Currier rows rest on 2 to 4 turn repeats each. Read nothing from them.

| Turn repeat | Word | ZL3b | IT2a |
|---|---|:-:|:-:|
| f6r.3 / f6r.4 | `dar` | | x |
| f35v.16 / f35v.17 | `daiin` | | x |
| f47v.11 / f47v.12 | `chy` | x | |
| f78v.22 / f78v.23 | `qol` | x | x |
| f82r.3 / f82r.4 | `qokaiin` | x | x |
| f84r.22 / f84r.23 | `dar` | x | x |
| f84r.39 / f84r.40 | `qokeedy` | x | x |
| f87r.13 / f87r.14 | `daiin` | x | x |
| f90r2.5 / f90r2.6 | `daiin` | | x |

## Checks made after the score

From `checks.json`, 200 copies of the manuscript's words shuffled within each
page. None of them decides.

| | ZL3b | IT2a |
|---|---:|---:|
| 1% planted at the turn, lower bound above 1 | 200/200 | 200/200 |
| True R about 1.5 (5 planted), upper bound below 1.5 | 4/200 | 3/200 |
| True R = 1, upper bound below 1 | 12/200 | 8/200 |
| Inner O/E with no real adjacency, plan's null | 0.99 | 1.00 |
| Inner O/E with no real adjacency, literal null | 0.55 | 0.55 |

- A 1% dittography at the turn would have been seen.
- A real R of 1.5 would rarely have been called refuted.
- The interval runs somewhat low: at R = 1 it lies wholly below 1 more often
  than the nominal 2.5%. The forecast copies show the same (7/200 and 21/200).

## What the plan got wrong or left weak

**The inner null.** "Re-drawn from another inner position" can leave out only
the second word's own slot (literal), or also the first word's slot (the
plan's, matching the turn null).

- **Plan's reading (applied):** refuted.
- **Literal reading:** mixed, with upper bounds 1.99 and 2.38. It lets a word
  match itself. On shuffled words it gives inner O/E 0.55 where 1 is right, so
  it reads R about 1.8 times too high. It reaches "refuted" in 5 of 200 copies
  with R = 1.

The choice was committed before any observed repeat count (987e14b0).

**The plain-arm bar.** The coordinator amended it before the plan was pushed.

- **Amended (applied):** 1/20 and 1/20, pass.
- **Issue's first bar** (interval includes 1 in at least 18 of 20): ZL3b 19/20,
  IT2a 17/20, control-failed.

**0 over 0.** The plan counts a resample with no inner repeat as R = infinity,
also when it has no turn repeat. Latin's inner repeats sit on few pages, so
this happens in the Latin copies. One plain copy per transcription has neither
kind of repeat and reads as support. With 0/0 as R = 0:

| Plain Latin copies | ZL3b | IT2a |
|---|---:|---:|
| Lower bound above 1 | 0/20 | 0/20 |
| Interval includes 1 | 17/20 | 14/20 |

The amended gate passes either way. The manuscript has about 250 inner repeats,
so no resample of it is affected.

The amendment's stated reason says each zero copy gives [0, 0]. Under the plan's
convention that holds for only some of them. The committed text was left as is.

**Reach of "refuted".** At these counts a text with R = 1 reaches it in one
transcription only about 36% of the time (73/200 and 70/200). Here both point
values fell below 1.

**The planted arm is weak evidence.** Latin's inner repeat rate is very low, so
a 1% plant gives a huge R. The shuffled-manuscript plant above is the better
guide to sensitivity.

## Commands

| Command | Exit |
|---|---:|
| `sh scripts/t1667_run.sh controls` (two runs, `PYTHONHASHSEED` 0 and 1, `cmp` 0) | 0 |
| `sh scripts/t1667_run.sh score` (same, `cmp` 0) | 0 |
| `sh scripts/t1667_run.sh checks` (same, `cmp` 0) | 0 |
| `python3.14 -B -s scripts/t1667_graph.py` | 0 |

Plan and scripts: 987e14b0. Control and forecast results: 7d975b0a, before the
score. Score: 7af1f7bb. The vendored `scripts/data_graphs.py` is older than the
current drawing module in `legend`; it was used unchanged.
