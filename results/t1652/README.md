# T1652: is the sh-then-q link made by a shared place on the line?

**Verdict: supported.** Among words at the same place on the line, the next word still starts with q far
more often after sh than after its ch twin. In IT2a the gap is +14.12 points with place held fixed
against +14.17 without. Rule and choices: [plan.md](plan.md).

## Deciding values (IT2a)

| Value | Observed | Bar | Result |
|---|---:|---|---|
| Planted copies passing p below .01 | 20 of 20 | at least 18 | passes |
| p of the stratified gap (10,000 permutations) | .0001 | below .01 to support, above .05 refutes | supports |
| Stratified over unstratified gap | 0.997 | at least .5 to support, under .25 refutes | supports |

| Reading | Tokens sh / ch | q after sh / ch | Unstratified | Stratified | Share | Null mean | p |
|---|---:|---:|---:|---:|---:|---:|---:|
| IT2a (deciding) | 1,799 / 2,555 | 626 / 527 | +14.17 | +14.12 | 0.997 | +3.77 | .0001 |
| GC2a (exploratory) | 1,877 / 2,874 | 641 / 574 | +14.18 | +14.18 | 1.000 | +4.31 | .0001 |

Gaps are in points. p = .0001 is the floor, 1/10,001.

The null mean is what twin types give with the sh/ch labels permuted. Some twin types have more sh tokens
and are also followed by q more often. Taking it out leaves +11.54 unstratified and +10.35 stratified in
IT2a (share 0.897), and +10.79 and +9.88 in GC2a (share 0.915). This reading was added after the control
and before the score. It decides nothing.

## Control

| Reading | Forecast share passing (bar .95) | Planted copies passing (bar 18) |
|---|---:|---:|
| IT2a | .963 | 20 of 20 |
| GC2a | .978 | 19 of 20 |

[forecast.md](forecast.md) was pushed before any gap. [control.md](control.md) was pushed before the score.

## By bin (not deciding)

IT2a. The gap is positive in every one of the 10 strata that hold tokens ([score.md](score.md)).

| Fifth of the line | By the sh/ch word's fifth | By the next word's fifth |
|---|---:|---:|
| 1 (leftmost) | +16.01 | +8.00 |
| 2 | +9.78 | +16.17 |
| 3 | +15.49 | +11.10 |
| 4 | +13.91 | +14.92 |
| 5 | +16.99 | +15.54 |

![IT2a q-next gap by each word's fifth of the line](score.svg)

## By Currier language (not deciding)

| Reading | Language | Tokens sh / ch | Unstratified | Stratified | Share | Null mean | p |
|---|---|---:|---:|---:|---:|---:|---:|
| IT2a | A | 551 / 925 | +8.95 | +8.97 | 1.002 | +2.02 | .0001 |
| IT2a | B | 1,224 / 1,604 | +14.79 | +14.64 | 0.990 | +3.35 | .0001 |
| GC2a | A | 543 / 1,009 | +9.14 | +9.28 | 1.015 | +2.15 | .0001 |
| GC2a | B | 1,308 / 1,840 | +14.52 | +14.50 | 0.998 | +4.26 | .0001 |

Pages with no language mark hold about 40 tokens. Their rows are in [score.md](score.md).

## How far this goes

- Place is held in fifths of the line. A drift inside a fifth is still in the gap.
- Only place is held. The line's q share is not (T619 held it).
- The control plants an added link of about 5.4 points. It tests the p rule, not the share rule.
- The rule calls a pass "a word-pair habit". The test shows that place on the line does not make the link.
  It does not show what does.
- IT2a and GC2a transcribe the same pages. No reading of any word is implied.

## What the plan got wrong

- The share rule divides two raw gaps, and both hold the part that twin types give. The plan reported
  that part but left it in the share. Both readings pass: 0.997 with it, 0.897 without. The verdict does
  not change. The quarter bar (+3.54) is also below that part alone (+3.77).
- "About 5.4 points" in the plan is the link added to a copy. A copy's whole gap averages +9.63 in IT2a,
  because it keeps the twin-type part.
- The plan's command list leaves out the graph and repeat scripts.

No bar was changed.

## Commands

From the repository root, Python 3.14 standard library, one process under `nice -n 10`. `<dl>` is the
download folder.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1652_twins.py <dl>` | 0 |
| `python3.14 -I -B scripts/t1652_lib.py` | 0 |
| `python3.14 -I -B scripts/t1652_forecast.py <dl>` | 0 |
| `python3.14 -I -B scripts/t1652_control.py <dl>` | 0 |
| `python3.14 -I -B scripts/t1652_score.py <dl>` | 0 |
| `python3.14 -I -B scripts/t1652_graph.py` | 0 |
| `bash scripts/t1652_repeat.sh <dl> <scratch>` | 0 |

The last command scores twice more and compares both runs with the committed files. It then remakes the
twin list, forecast, control and score under `PYTHONHASHSEED` 0 to 4 in a copy of the scripts. Every
comparison is byte-identical.
