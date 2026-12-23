# T1309: recount of T432

**Verdict: refuted under the fixed rule.** 63 of 65 deciding values match. Two fail.
The rise in glyph count itself reproduces.

## Failing values

1. **The verdict row.** T432's rule needs p < .05/3 = .01667 in both transcriptions. My
   deciding draws give IT2a glyphs p = .0185 (T432: .0151), so the rule returns `undecided`
   instead of `supported: glyphs`. The p value itself is inside its 3-standard-error
   tolerance (2.8 standard errors apart).
2. **F488 IT2a signed mean.** F488 says +.21. The recount is +.2046, which rounds to +.20.
   T432's own table (+0.205) matches. F488's note already records this (F1125).

## How fragile the first failure is (exploratory, run after the results)

| Glyph p, 1,000,000 draws | Value | Standard error | Bar |
|---|---:|---:|---:|
| ZL | .00466 | .00007 | .01667 |
| IT2a | .01647 | .00013 | .01667 |

The long run puts IT2a just under the bar, by 1.6 standard errors. A 10,000-draw run has a
standard error of .0013 there, so its verdict depends on the seed. T432's .0151 and my .0185
fall on opposite sides. `supported` is not a stable result of the stated test at 10,000 draws.

## What matched

| Value | ZL | IT2a |
|---|---:|---:|
| Rings / labels | 20 / 258 | 20 / 258 |
| Glyph mean abs rho | .350 | .330 |
| Glyph signed mean rho | +.217 | +.205 |
| Glyph rings rising | 15 | 15 |
| Glyph p, this run (T432) | .0052 (.0055) | .0185 (.0151) |
| i glyph mean abs rho | .134 | .133 |
| e glyph mean abs rho | .157 | .165 |

Also matching: ring sizes, i and e p values, the 20 per-ring correlations, the control
(10/10) and the T432b dropped-label and other-label rows. The clock-angle figures were out of
scope and not recounted. Per-seed control values are listed but not compared, because they
depend on which labels receive the planted strokes.

## Blind pass

The first pass counted `?` and `@nnn;` as glyphs, where T432 drops them. It gave glyph mean
abs rho .3432 and .3368, p .0075 and .0118. Ring counts and ring sizes already matched. The
unstated steps and their effects are in `unstated.csv`. The largest is what counts as a glyph:
with single EVA letters the result is not supported (p .048 ZL, .088 IT2a).

## Commands

Run from the repository root with data in `~/Source/voynich-log/dl/ivtff`. All exited 0.

```sh
nice -n 10 python3.14 -I -B scripts/t1309_recount.py > results/t1309/blind.txt
nice -n 10 python3.14 -I -B scripts/t1309_final.py results/t1309 > results/t1309/final.txt
nice -n 10 python3.14 -I -B scripts/t1309_explore.py > results/t1309/explore.txt
```

The blind and final passes were each run twice; `cmp` found no difference.

## Text slips

| File and line | Slip |
|---|---|
| findings.csv:489 (F488) | IT2a signed mean +.21 should be +.20 |
| findings.csv:489 (F488) | the per-ring range -.49 to +.69 is ZL only; IT2a runs -.50 to +.77 |
| results/t432/t432.md:8-23 | the control uses 2,000 shuffles (scripts/t432_zodiac_count.py:73); the report does not say so |
| scripts/t432_zodiac_count.py:8 | the docstring's 10,000x does not hold for the control |

No number in t432.md or t432b.md differs from the recount beyond its tolerance.
