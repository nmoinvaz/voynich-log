# T1572: recount of T097 (chant stream rho)

## Verdict

**supported.** All 33 rows of checks.csv match: 1,659 chants, the unit counts and stream rho of all
11 texts, the F094 values, the gate (chant sung-word rho +0.94, bar +0.30) and the call.

The match holds under the reviewed code's conventions (unstated.csv), with the loader as it ran
when logged (letters inside `{..}` deleted).

| Text | Logged loader | Committed loader (letters kept) |
|---|---|---|
| Voynich A units / rho | 11,232 / +0.46 | 11,194 / +0.45 |
| Voynich B units / rho | 23,039 / +0.62 | 22,996 / +0.62 |

## Caveat on the language and Timm values

The reviewed Spearman gives tied values different ranks, in first-seen order. Many cells have no
within-word pair, so ties are common. With average ranks (values.csv against variants.csv, row
`ties`):

| Text | Reviewed ranks | Average ranks |
|---|---|---|
| Vietnamese | -0.18 | -0.06 |
| Timm generator | +0.12 | +0.16 |
| Italian | -0.02 | +0.01 |
| Voynich A | +0.46 | +0.47 |

F094's language range "-0.18 to +0.09" would read -0.06 to +0.09. Chant moves by less than 0.01, so
the gate and the call do not change.

## Blind pass

blind.tsv was committed before any T097 code was read. It gave 1,725 chants, chant rho +0.96 /
+0.95 / +0.94, A +0.72, B +0.68, Timm +0.21 and languages -0.15 to +0.10. It did not reproduce the
logged numbers, but it gave the same gate outcome. unstated.csv lists the differences.

## What ran

`sh scripts/t1572_run.sh <scratch>`, exit 0 (Python 3.14, standard library, one process, nice 10).
It reruns the blind pass and compares it with blind.tsv, then runs the recount under
PYTHONHASHSEED 0 to 4 and compares all outputs byte for byte. See run.log.

Inputs: dl/cantus/csv/chant.csv, dl/bible/*.xml, and from the voynich-research repository
voynich_20261028/data/ZL3b-n.txt (same bytes as dl/ivtff/ZL3b-n.txt) and
voynich_phase6/data/timm_generated_text.txt.

No value is a shuffle score, so no draw-based tolerance was needed. The chant draw uses the code's
seed 1. Seeds 0, 2 and 3 were tried after the results and are exploratory.

After the blind commit, scripts/t1572_blind.py got an entry-point guard so the recount can import it.
Its output is unchanged.

## Not covered

The other columns of results/t095_100.md belong to T095, T096 and T098 to T100.

## Reading before counting

The row search also printed the T095 row of tasks.csv. Docstrings of the battery, vx.py, mx.py and
datatypes_screen.py were printed with the header-only command; the mx.py one gives the Volpiano
symbols and break marks.

## Text slips

- tasks.csv:96 (T095 row) says "30k-word random chant sample (>= 8 words each)". The sample has
  27,778 sung words: the code counts hyphen runs, not words.
- tasks.csv:98 (T097 row) says "cells with expected >= 20". The code applies this to the across
  table only and also omits cells with no across pair (scripts/t066_stream.py).
- scripts/t063_two_processes.py:10 `rank` does not average ties (see the caveat above).
