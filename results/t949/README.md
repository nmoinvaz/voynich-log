# T949 · Does a word come back shorter on the page?

**Refuted.** When two word forms one glyph apart share a page, neither the longer nor the shorter
tends to be used first. ZL3b B gives V = +.0038 (p = .54) and IT2a B gives V = -.0004 (p = .96).

![V per cell, with controls](t949.svg)

[Plan](plan.md) · [Gate and natural control](gate.json) · [Score](score.json)

## Result

V is how much more often the longer form comes first, over what unrelated pairs of the same shape
on the same page show.

| Measure | ZL3b B | IT2a B | ZL3b A |
|---|---:|---:|---:|
| units (matched deletion pairs) | 5,281 | 5,095 | 1,715 |
| deletion pairs left out, no match | 443 | 387 | 253 |
| V | +.0038 | -.0004 | +.0061 |
| sd under page shuffles | .0063 | .0065 | .0120 |
| p, two-sided | .544 | .955 | .616 |
| \|V\| + 1.96 sd (refuted below .025) | .016 | .013 | .030 |

B decides. A is beside and is too small to refute on its own.

An effect the size of the pilot's 5% plant (V = .022) is above both B values plus 1.96 sd.

## Gate, 200 shuffled copies of ZL3b B per arm

| Arm | Mean V | Shorter | Longer | Refuted | Required | Pass |
|---|---:|---:|---:|---:|---|---|
| 7% planted shorter | +.030 | 196 | 0 | 0 | shorter >= 170 | yes |
| 7% planted longer | -.027 | 0 | 185 | 4 | longer >= 160 | yes |
| no plant | .000 | 1 | 1 | 192 | calls <= 8, refuted >= 150 | yes |
| q 1.6 points lower | +.004 | 6 | 0 | 184 | calls <= 20 | yes |
| e 1.6 points lower | +.004 | 6 | 1 | 179 | calls <= 20 | yes |

## Natural control, 10 stretches per text

| Text | Mean V | Mean of \|V\| | Calls |
|---|---:|---:|---:|
| Latin | -.0023 | .0244 | 0 |
| Italian | +.0029 | .0064 | 0 |
| German | -.0012 | .0085 | 0 |
| English | -.0027 | .0184 | 1 |
| Pliny | -.0012 | .0108 | 0 |

It passes: every text's mean V is under .01 in size, and 1 of 50 stretches calls (limit 4). The
rule said "mean |V|". It was read as the size of the mean, which the coordinator approved before the
gate ran. Read as the mean of |V|, Latin, English and Pliny would fail, as they must with no effect
present.

Timm's generator, 20 texts: mean V +.0012, range -.0074 to +.0110, no calls, all 20 refute.

## Exploratory

* Removing any one dropped glyph leaves |V| under .01 in both B readings (at most .0052 and .0029).
* Dropped `k` is the largest V among glyphs with 300 or more B units: +.027 in ZL3b (332 units) and
  +.037 in IT2a (322). It is one of about 25 glyphs, picked after the fact.
* The unrelated pairs are not at zero. The longer of them comes first more often than chance by
  +.015 in ZL3b B and +.010 in IT2a B, and less often by .016 in ZL3b A. No test was run on these.
  Without the matched pairs, ZL3b B would read +.019 toward "longer first".

## Limits

* A glyph drifting down the page at three times F439's figure called "shorter" in 8 to 17% of pilot
  draws. The matched pairs remove length drift but only part of a single glyph's.
* Order is read over a page. A shorter form that first appears on an earlier page is not seen.
* Natural text is read as runs of `a-z`, so other letters split a word, mostly in German.
* One design dropped in the pilot ran on the real order to count units. Its value was never printed
  or read.

## Checks

* `scripts/t949_run.py` gives byte-identical `gate.json` and `score.json` with and without `-I`.
* A separate brute-force recount of V, sharing no code, matches units and V in all three cells.

## Run

```
t949_run.py REPO DL results/t949 gate
t949_run.py REPO DL results/t949 score
t949_graph.py results/t949
```
