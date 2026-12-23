# T1670 plan: does Latin verse drift along the line by its own null?

Issue #1273. A new test, not a recount. Measure only; a calibration after T1646.

## Seen before this plan

T1637 committed type counts for this text (`results/t1637/classes.md`): 397 lines, 1,731 mid-line
tokens, **no** eligible class, and none without the 5-pair floor either. That would leave Q with no class
in it. The rule is not changed to get one. This run checks the count and reports what follows from it.

No D or Q of the Regimen has been computed. To write the parsing rule, the HTML was read and words per
line were counted.

## Text and parsing

`<dl>/regimen`, the IntraText pages listed in `pages.txt`, read as latin-1. T1637's loader, unchanged
(`t1637_load.regimen`):

- one `<p>...</p>` block without attributes is one verse line. Headings are not in such blocks. Blocks
  with attributes are blank spacers;
- tags are replaced by a space and entities decoded. The line is split at white space;
- each word is folded as in T1637: lower case, marks stripped, æ to ae, œ to oe, j to i, v to u, letters
  only.

Lines of 4 to 14 words are kept (the issue's bound). The preface page is verse and is kept. Inputs must
match `results/t1637/SHA256SUMS`.

## Classes and units

One letter is one unit. Positions 0 and last of a line are never read. A class X/Y holds pairs of types
that differ in that one letter, each with 30 or more mid-line tokens. **Choice:** as in T1646, a class
needs 5 or more such pairs. The count without that floor is checked too. Classes are listed from type
counts before any position.

## Statistic and null

T1600's D per class, T1633's sign-free Q, Q/k. 10,000 within-line shuffles, seed 1670.
p = (1 + shuffles with Q at or above the observed Q) / 10001.

## Forecast, before the control and before any observed Q

T1646's forecast, unchanged: each class's D is +.03 plus its D in one null shuffle, drawn for each class,
pooled into Q. 10,000 copies. q is the share with p below .01.

**q below 0.97: stop, control-failed.** With no class in Q, every Q is 0, every p is 1 and q is 0.

## Positive control, scored first, if the forecast passes

20 planted copies must pass p below .01 in at least 18. 20 unplanted copies at most 1. Either failing is
control-failed. The plant is T1646's.

## Decision, if both pass

| Regimen p | Verdict |
|---|---|
| below .01 | supported |
| above .05 | refuted |
| any other | mixed |

**Undecided** if two runs differ in any byte.

## Reported, not deciding

- Line count, token count, mid-line token count, words per line.
- Every type with 30 or more mid-line tokens.
- Classes, twin pairs and twin tokens at lower type floors (20, 10, 5), for a later design. These are
  counts, not a second test: no position is scored at any floor.
- Q/k against T1633's GC2a Q/k and per class, if Q exists.

## Code and commands

`scripts/t1670.py` wraps `scripts/t1646.py` and `scripts/t1637.py`, unchanged. Python 3.14, standard
library, at most 2 processes at `nice -n 10`. A phase for the control and the score is written only if
the forecast passes.

```
python3.14 -B -s scripts/t1670.py check
bash scripts/t1670_run.sh <dl> <scratch>
```

`t1670_run.sh` runs the forecast under hash seeds 0 and 1 and compares the outputs byte for byte.
