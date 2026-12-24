# T1713: does a page that writes longer e and i runs also add the plume to ch?

Issue #1318. Plan: [plan.md](plan.md). No decoding: word forms and their places are counted.

## Verdict: refuted

`IT2a`, 84 pages: r = -.522, one-sided p = .9999. The bar for refuted is p above .05.

The two leans do go together, **the other way round**. Pages with longer `e` and `i` runs write
more `ch` and less `sh`. The lower tail has p = .0002. It decides nothing, since the rule tests one
side.

## Deciding values

| Value | Bar | `IT2a` | `GC2a` (exploratory) |
|---|---|---:|---:|
| Calibration: copies with p below .01 | at most 1 of 20 | 0 | 0 |
| Forecast: copies with p below .01 | at least 970 of 1,000 | 1,000 | 1,000 |
| Positive control: copies with p below .01 | at least 18 of 20 | 20 | 20 |
| Pages | | 84 | 93 |
| r | | -.522 | -.546 |
| p, one-sided upper | supported below .01, refuted above .05 | .9999 | 1.0000 |

A positive r means a page with longer runs writes more `sh`.

## Not deciding

"p below" is the lower tail. Every upper-tail p here is above .99.

| Reading | `IT2a` pages | r | p below | `GC2a` pages | r | p below |
|---|---:|---:|---:|---:|---:|---:|
| Deciding reading | 84 | -.522 | .0002 | 93 | -.546 | .0001 |
| `e` runs only | 64 | -.453 | .0018 | 66 | -.445 | .0019 |
| `i` runs only | 62 | -.424 | .0023 | 67 | -.460 | .0007 |
| Currier B only | 65 | -.530 | .0002 | 68 | -.552 | .0001 |
| Without shared tokens | 67 | -.415 | .0045 | 69 | -.445 | .0012 |
| Cell floors of T1663 and T1679 | 79 | -.522 | .0002 | 82 | -.554 | .0001 |
| Permuted within section and hand | 84 | -.522 | .0094 | 93 | -.546 | .0041 |
| Strata split by section and hand | 81 | -.466 | .0071 | 90 | -.485 | .0029 |

* The word tie between shared tokens (about -.01) is far too small to give this r.
* Some of r lies between section-and-hand groups. Permuting inside a group, the null centers on
  -.18 in both files, not on 0. The observed r is still below that null.

Power beside the gates, copies with p below .01:

| Made-up arm | `IT2a` | `GC2a` |
|---|---:|---:|
| Shared lean .4 only, without shared tokens | 967 of 1,000 | 976 of 1,000 |
| Shared lean .4 beside each class's own lean | 102 of 200 | 98 of 200 |

The second row limits what "refuted" can rule out: a shared lean of .4 on top of own leans gave p
above .05 in 40 of 200 `IT2a` copies. No such copy came near the observed r. The lowest was -.16.

## A check by another path

`crosscheck.json` recomputes r from the per-cell z that T1663 and T1679 committed, without this
task's scorer. It matches the "cell floors" row in both files within 1e-9. The score run also
checked every such cell against those committed z.

## A code fix made before any forecast value was written

The first forecast run stopped with `KeyError: 'e'` (exit 1, both files). Building cells narrows the
glyph list that T1663's twin loader reads, so the second load in one run failed. No forecast value
was written or printed, and the manuscript had not been scored.

Commit `e4b5c4ab` restores the list before each load and adds an assert to `check`. Rule, seeds and
bars did not change. The calibration run again with the fix was byte-identical to the committed
files.

## What the plan got wrong

* **A relation had been computed.** The plan says none had. T1679's report gives a signed Spearman
  correlation between its page score and T1663's pooled score (`ch`/`sh`, `o`/`qo` and `t`/`k`
  together): +.36 in `IT2a`, +.38 in `GC2a`, with no significance. Its sign already pointed to this
  result. The plan was written without it.
* **Direction matters to the verdict.** The rule does not name T1663's A form for this test.

| Reading | Plume z counts | `IT2a` r | p, upper | Verdict under the bars |
|---|---|---:|---:|---|
| Plan, fixed before any value | `sh` (plume added) | -.522 | .9999 | refuted |
| T1663's own A form | `ch` | +.522 | .0002 | supported |

The plan's reading stands. The issue asks whether such a page adds the plume, and it does not.
The second row is the same numbers with the sign turned. It is not "a hand that writes more
strokes": the longer runs come with the glyph that has no plume.

## Limits

* r cannot tell a hand's habit from anything else on a page that moves both choices, such as topic.
* Run lengths and plumes are both read by eye. `IT2a` and `GC2a` agree, but both read the same ink.
* The null holds the word, not its neighbors.
* The result was seen once, on the side the rule does not test. It needs its own test or recount
  before it is used as a finding.

## Commands

Python 3.10, standard library, one process at below-normal priority. `<dl>` holds the
transliteration files.

| Command | Commit of its output | Exit |
|---|---|---|
| `py -3.10 -B -s scripts/t1713_lean.py check` | none | 0 |
| `py -3.10 -B -s scripts/t1713_premise.py <dl>` | 85de9602 | 0 |
| `bash scripts/t1713_phase.sh calibration <dl>` | 1cca4b27 | 0, 0 |
| `bash scripts/t1713_phase.sh forecast <dl>`, before the fix | none | 1, 1 |
| `bash scripts/t1713_phase.sh forecast <dl>` | 0cc15219 | 0, 0 |
| `bash scripts/t1713_phase.sh control <dl>` | 1b20528b | 0, 0 |
| `bash scripts/t1713_phase.sh score <dl>` | aa584f8d | 0, 0 |
| `py -3.10 -B -s scripts/t1713_crosscheck.py` | 3aab1b2f | 0 |
| `bash scripts/t1713_repeat.sh <dl> <scratch>` | this one | 0 (see below) |

The first run had `PYTHONHASHSEED=0` and the repeat had 1. All ten JSON files were
byte-identical. No value depends on set order, so there is no spread to report.

The repeat script's own exit status was not recorded. Every step in its log is exit 0 and every
file is `same`, so by the script it was 0.
