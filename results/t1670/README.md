# T1670: does Latin verse drift along the line by its own null?

**Verdict: control-failed.** The Regimen sanitatis Salernitanum cannot carry the test. Only one word type,
`et` (42), has 30 or more mid-line tokens, so no two such types differ in one letter. There is no class,
no Q and nothing to plant. The hypothesis is neither supported nor refuted.

Plan: `plan.md`. Issue #1273. No D or Q of the text was computed.

## Deciding values

| Value | Found | Bar | Met |
|---|---:|---|---|
| Substitution classes with 5 or more twin pairs (T1646's floor) | 0 | 1 or more, for Q to exist | no |
| Substitution classes with 1 or more twin pair | 0 | 1 or more, for Q to exist | no |
| Forecast share of planted copies with p below .01 | 0.0000 | 0.97 or more | no |
| Positive control, planted copies | not run | 18 of 20 or more | - |
| Positive control, unplanted copies | not run | 1 of 20 or fewer | - |
| Regimen Q, p | not computed | below .01 or above .05 | - |

q = 0 is not a measure of a weak test. With no class every Q is 0 and every p is 1.

## The text

| Count | Found |
|---|---:|
| Verse lines | 397 |
| Tokens | 2,525 |
| Mid-line tokens | 1,731 |
| Mid-line types | 1,048 |
| Mid-line twin tokens | 0 |

Lines hold 4 to 10 words, so the 4 to 14 bound drops none.

## Lower floors, not deciding

Counts only, for a later design. No position was scored at any floor.

| Type floor | Classes with 5+ pairs | All classes | Twin pairs | Twin tokens |
|---:|---:|---:|---:|---:|
| 30 (the rule) | 0 | 0 | 0 | 0 |
| 20 | 0 | 0 | 0 | 0 |
| 10 | 0 | 1 | 1 | 33 |
| 5 | 0 | 3 | 3 | 94 |

A lower floor would not rescue the test. This is an inference from the counts, not a forecast: at floor 5
the twins hold 94 tokens, about 1% of the 9,320 that gave T1646 a forecast share of .84. A test on a text
of this size needs another measure than frequent twin types.

## What the issue and plan got wrong

- **The premise.** The issue assumed the Regimen has twin classes. T1637 had already committed type
  counts showing none (`results/t1637/classes.md`), before this task was filed. T1646 did not score the
  Regimen.
- **GC2a comparison.** Q/k against T1633's GC2a Q/k, and per class, cannot be reported.

No bar was changed.

## Commands

Python 3.14, standard library, at `nice -n 10`, at most 2 processes. `<dl>` is the repo's `dl` folder.
Inputs are checked against `results/t1637/SHA256SUMS`.

| Command | Exit | Note |
|---|---:|---|
| `python3.14 -B -s scripts/t1670.py check` | 0 | hash seed 0 |
| `bash scripts/t1670_run.sh <dl> <scratch>` | 0 | seeds 0 and 1, byte-identical |

No value depends on set order, so two hash seeds were run, not five.
