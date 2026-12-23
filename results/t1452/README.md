# T1452: independent recount of T413e (issue #1055)

**Verdict: supported under the issue's rule, but one row of the frozen plan fails.** Every logged
value reproduces exactly with the reviewed code's seeds. With my own seeds, counts, S, p, control
outcomes, calls and verdict hold; IT2a's Voynich best P is 100 against the logged 102
(`results/t413e/t413e.md:17`).

## The failing row

`plan.md` lists the Voynich best P as exact. That was a mistake in the plan: I assumed best P was
the argmax of R(P), which needs no draws. T413e takes the argmax of R(P) over its null mean, so it
is draw-based. The issue asks for exact matches only on values without draws.

Read strictly by `plan.md`, the verdict is refuted on that row. The coordinator decides.

Best P over 20 null seeds of 500 draws (`bestp.json`, made after the judged run):

| Transcription | Best P, seeds | Top three with 10,000 pooled draws |
|---|---|---|
| ZL | 54: 17, 56: 3 | 54: 2.324, 56: 2.278, 52: 1.848 |
| IT2a | 104: 7, 102: 6, 106: 2, 96, 98, 100, 108, 110: 1 each | 104: 1.3172, 102: 1.3169, 106: 1.3162 |

IT2a's best P is a flat ridge and carries no information. ZL's is mostly stable.

## Voynich rows

Logged values are also what the seed replay gives.

| Transcription | Value | Logged | Own seed | Tolerance |
|---|---|---:|---:|---:|
| ZL | events | 695 | 695 | exact |
| ZL | pairs | 425 | 425 | exact |
| ZL | best P | 54 | 54 | exact |
| ZL | S | 2.21 | 2.37 | 0.59 |
| ZL | p | .8064 | .7844 | .104 |
| IT2a | events | 79 | 79 | exact |
| IT2a | pairs | 68 | 68 | exact |
| IT2a | best P | 102 | 100 | exact (fails) |
| IT2a | S | 1.30 | 1.33 | 0.22 |
| IT2a | p | .9840 | .9741 | .040 |

## Planted controls

| Transcription | Plant | Logged S | Own S | Logged p | Own p | S over 20 plant seeds | Seeds passing |
|---|---|---:|---:|---:|---:|---|---:|
| ZL | dip 35 | 45.10 | 27.10 | .0020 | .0020 | 15.19 to 49.52 | 20 |
| ZL | dip 70 | 47.79 | 65.84 | .0020 | .0020 | 36.53 to 67.53 | 20 |
| ZL | uniform | 5.03 | 4.28 | .0938 | .1637 | 2.30 to 5.11 | 20 |
| ZL | line ends | 2.03 | 1.87 | .6946 | .7745 | 1.42 to 5.53 | 19 |
| IT2a | dip 35 | 3.36 | 1.68 | .3653 | .9501 | 1.68 to 7.99 | 1 |
| IT2a | dip 70 | 3.33 | 3.78 | .3234 | .2735 | 1.63 to 7.14 | 4 |
| IT2a | uniform | 2.41 | 1.96 | .7325 | .8762 | 1.31 to 4.73 | 20 |
| IT2a | line ends | 2.09 | 2.49 | .7725 | .6587 | 0.97 to 4.25 | 20 |

ZL's controls pass and IT2a's dip controls fail, as logged. IT2a's marks are too few for this test.

The own-seed tolerances on planted rows are weak. Six p tolerances exceed 1 and cannot fail. The
sharp test for planted rows is the seed replay, which matches all of S, p, pairs and best P.

## Disagreements with the repo's text

1. F441 and the report call the events "doubt marks" and "'?' marks". The 695 and 79 are events
   after marks within 2 characters on a line are joined. Before joining there are 737 in ZL and
   124 in IT2a.
2. The report says "P 20-120". The code tries even P only. Trying every P changes no call.
3. The two dip plants use the same seed (413 + the length of the plant's name, 425 for both).
4. The report does not say that R(P) is divided by its null mean at each P before the maximum.
5. ZL's line-end control passes in 19 of 20 plant seeds, as expected of a p > .05 control.

## Unstated steps

Each row turns one reviewed convention back to my blind guess, with own seeds and one plant seed.
Voynich values; "ctl" is the control outcome. Full table with events: `unstated.csv`.

| Step (reviewed code) | Changed to | ZL pairs | ZL S | ZL p | ZL ctl | IT2a pairs | IT2a S | IT2a p | IT2a ctl |
|---|---|---:|---:|---:|---|---:|---:|---:|---|
| (judged reading) | | 425 | 2.37 | .7844 | pass | 68 | 1.33 | .9741 | FAIL |
| Pages: f\<n\>r/v only, no fRos | every page | 430 | 1.96 | .9042 | pass | 68 | 1.33 | .9741 | FAIL |
| Paragraph start: `<%>` or `@` locus | `<%>` or new page | 425 | 2.32 | .7864 | pass | 68 | 1.41 | .9721 | FAIL |
| Pairs and shuffle within a paragraph | within a page | 663 | 5.38 | .0579 | pass | 111 | 1.37 | .9601 | FAIL |
| Characters: a-z, `?`, `@nnn;` | all, spaces too | 412 | 3.34 | .4431 | pass | 57 | 1.25 | .9421 | FAIL |
| `[a:b]` as wide as its first reading | one character | 424 | 2.09 | .8703 | pass | 68 | 1.33 | .9741 | FAIL |
| Marks within 2 characters join | each separate | 605 | 2.13 | .8184 | pass | 349 | 1.62 | .8603 | FAIL |
| One-line paragraphs dropped | kept | 425 | 2.37 | .7844 | pass | 68 | 1.33 | .9741 | FAIL |
| Even P only | every P | 425 | 2.39 | .8024 | pass | 68 | 1.33 | .9780 | FAIL |
| S: max of R(P) / mean R(P) | max R / mean max R | 425 | 1.03 | .3912 | pass | 68 | 1.02 | .3992 | FAIL |
| Pattern keeps its relative place | same offset | 425 | 1.90 | .8922 | pass | 68 | 1.88 | .7844 | FAIL |
| Plants keep each paragraph's count | one total | 425 | 2.37 | .7844 | pass | 68 | 1.33 | .9741 | FAIL |
| Dips: random phase, 15% jitter | fixed grid | 425 | 2.37 | .7844 | pass | 68 | 1.33 | .9741 | FAIL |
| Line-end plant: last 15% | last 5 characters | 425 | 2.37 | .7844 | pass | 68 | 1.33 | .9741 | FAIL |

No single change alters a call or a control outcome. The closest is pairing within a page: ZL's p
falls to .058, on one seed. The report states the shuffle is within the paragraph, so that row is
a variant, not a reading of the rule.

The call thresholds (periodic p <= .01, none p > .05) and the control pass rule are also unstated
in the report and taken from the code.

## How independent

- `plan.md` and the blind counts were pushed before `scripts/t413e_ink_dip.py` was opened.
- Before the plan I read the report, the T413 and F441 rows, the issue, and the closing comment of
  issue #39. The comment says each planted dip puts every event in the faint fifth of a cycle.
- The blind pass did not match: ZL 742 events, 555 pairs, S 1.38, p .14; IT2a 129 events, 268
  pairs, S 0.99, p .49. Its call (no rhythm in ZL) was the same.
- The exact matches therefore rest on conventions fitted from the reviewed code. They are not an
  independent confirmation of those conventions.
- `scripts/t1452_recount.py` imports nothing from the reviewed script.
- The data files are byte-identical to the research checkout's copies the reviewed script reads.
- `blind/` was written by the first version of the script. The final version gives the same blind
  counts, S and p, with a few more JSON keys.

## Run

Python 3.10.0 standard library, one process, below-normal priority. From the repo root, with
`DL` the IVTFF folder:

```sh
python -I -B scripts/t1452_recount.py DL results/t1452/judged --reading reviewed
python -I -B scripts/t1452_recount.py DL results/t1452/replay --reading reviewed --replay
python -I -B scripts/t1452_compare.py results/t413e/t413e.md results/t1452/judged/recount.json \
    results/t1452/replay/recount.json results/t1452/checks.csv
python -I -B scripts/t1452_recount.py DL OUT --reading reviewed --plant-seeds 1 --set merge=0
python -I -B scripts/t1452_unstated.py results/t1452
python -B scripts/t1452_bestp.py DL results/t1452/bestp.json
```

The toggle runs' JSON files are `toggle/<key>_<value>.json`.

The judged run, the seed replay and `checks.csv` are byte-identical across two runs. The compare
script exits 1 on the failing row. On a copy with two planted errors it reports both as well.
