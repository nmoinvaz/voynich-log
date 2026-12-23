# T1109 · Does an independent recount reproduce T774's gallows-head paragraph break test?

**Supported, with a plan defect.** Rebuilt from the plan alone, the count does not match: 436 units and a total
of 58 on ZL3b. After adopting the reviewed code's convention for each unstated step, every count matches T774.
The units are 442, the total is 56, E is 56.41, O/E is 0.99, the control is 1.63 and the gate passes on both readings.

The rule was fixed before counting (`plan.md`). Python standard library only. T774's scripts were read only
after pass 1 was on disk, to find the conventions. Pass 2 is therefore a check of the plan plus those conventions.
It is not independent of the reviewed code on those steps.

## Results (ZL3b decides)

| Quantity | T774 | Pass 1: plan text only | Pass 2: reviewed conventions |
|---|---:|---:|---:|
| Same-page breaks | 514 | 532 | 514 |
| Units (breaks kept) | 442 | 436 | 442 |
| Currier A / B | 102 / 340 | 97 / 336 (+3 on pages with no A or B) | 102 / 340 |
| O, seven-pair total | 56 | 58 | 56 |
| E, exact | 56.41 | 57.48 | 56.41 |
| O/E across the head | 0.99 | 1.01 | 0.99 |
| Control units, O, E, O/E | 2119, 504, 310.1, 1.63 | 2079, 491, 302.7, 1.62 | 2119, 504, 310.1, 1.63 |
| p (10,000 draws, my seed 1109) | .5896 | .4997 | .6009 (3 MC SE is .0147) |
| 95% interval | .864 to 1.121 | .879 to 1.132 | .862 to 1.122 (3 MC SE is .015) |
| Exact null SD (no draws) | not published | 3.82 | 3.90 (draw SD 3.92; published 3.96) |
| Gate: completed, detected of 20 | 20, 20 | 20, 18 | 20, 18 |
| Gate: exact chance of 16 or more of 20 | | .9994 | .9991 |
| IT2a: units, O, E, O/E | 434, 57, 55.98, 1.02 | 436, 59, 58.22, 1.01 | 434, 57, 55.98, 1.02 |
| IT2a control O/E | 1.63 | 1.62 | 1.63 |
| IT2a gate: completed, detected of 20 | 20, 19 | 19, 19 | 20, 19 |

Per-pair observed and expected counts across the head and on the control also match exactly in pass 2, on both readings
(`checks.csv`). The control passes (p .0001, O/E 1.63). The p<.05 cuts match (64 and 63).
The gate passes on both readings: every copy completed, and the exact chance of 16 or more detections is above .999.
The detected counts (ZL 18 against T774's 20) are draw-based and lie inside binomial noise, because the per-copy
detection chance is .96.

## Checks

83 rows per pass in `checks.csv`. Pass 1 fails 58 rows and pass 2 fails 1.

- The one pass-2 failure is `A interval low` for the Currier-A subset: .8696 against .8889. That is 3.6 MC SE under my seed.
  It is a descriptive row outside the verdict rule.
- Exploratory: under T774's stated `Random(774)` with `rng.choices`, the A and full-set low ends come out at .8889 and .8640,
  exactly as published (`seed774.csv`). The high ends (1.1278 against 1.1212 for the full set) and the B low end (.8011 against .8153) differ.
  I did not trace why. I read this as a draw-stream difference, not a count error.
- The toy page set (one break of each dropped kind) passes in `results.json` (`toy`).
- Reruns of pass 2 are byte-identical (`pass2/` against `pass2b/`, including stdout). Reruns of `checks.csv` and `cases.csv` are byte-identical.
  The pass-1 rerun is identical to the first pass-1 run apart from the added `conv` keys.

Failing cases are listed as `file:line` in `cases.csv` (16 units that differ between the two passes).
Typical cases: `dl/ivtff/ZL3b-n.txt:2916` (a page with no `$L`), `:375` (head `{c@132;h}o` opens on a rare gallows code),
`:8298` (head `<@H=3>tchedy` has an inline tag before the gallows).

## Unstated steps (plan defects)

Each row is a step the T774 plan leaves to other scripts. The effect column shows what ZL3b gives when only that step is
switched back to my plain reading (`ablation.txt`, exploratory).

| Unstated step | Reviewed convention | Where | Effect if read plainly |
|---|---|---|---|
| Page set | only pages with `$L=A` or `$L=B` | `scripts/t762_rerun.py:58`, `scripts/t760_heads.py:56` | breaks 532, units 445, O 58 |
| Gallows `G` | a word opening on a rare-glyph code (`@132;` and ten others) counts as a gallows | `scripts/t760_heads.py:23,41-43` | 8 heads lost; units 435, E 55.24, O/E 1.01 |
| `@NNN;` outside a comment | one readable glyph, class other | `scripts/t762_rerun.py:24,30` | units 434, control 2068, O/E 1.01 |
| Inline tags such as `<@H=3>` | every `<...>` removed | `scripts/t760_heads.py:33`, `scripts/t762_rerun.py:67` | units 441, E 56.64 |
| Unreadable opener | first glyph is `?` (a `?` later in the word is readable) | `scripts/t774_jump.py:36` | units 441, E 56.57, control 2111 |
| `[a:b]` | takes `a` | `scripts/t760_heads.py:34`, `scripts/t762_rerun.py:65` | `b` gives control 2100, O/E 1.61 |
| Interval ends | `sorted[int(.025n)]` and `sorted[int(.975n)-1]` | `scripts/t767_head.py:121-123` | headline ends unchanged; small subsets shift |
| Bootstrap draw call | `Random(774)` is stated; `rng.choices` is not | `scripts/t767_head.py:128` | draw-based values shift within MC error |
| Gate plant ("T708's plant") | not read; I wrote my own swap plant | | detected counts differ (18 against 20); the pass rule is unaffected |
| Locus types | any `P` subtype (`P0 Pb Pc Pr Pt`), other loci ignored | `scripts/t760_heads.py:60` | none |
| `<->`, `<~>`, apostrophes, `{}` | gaps and apostrophes dropped, braces stripped | `scripts/t762_rerun.py:65-67` | none on any count |
| `fRos` loci | not paragraph loci | `scripts/t760_heads.py:60` | none |

Four of these (page set, rare gallows, `@NNN;`, inline tags) each break a published count when missed. The plan names
"T762's `written` loader" and "T760's `classify`" but states none of them.

## Limits

- Pass 2 takes T774's conventions, so it shows the stated rule plus those conventions give T774's numbers. It does not test whether the conventions are sound.
- I did not read T708's plant. The gate passing rests on my own plant plus the exact binomial chance.
- Pass 1 and pass 2 read the same IVTFF text. IT2a is not a second sample.

## Files

`plan.md`, `checks.csv`, `cases.csv`, `ablation.txt`, `seed774.csv`, `pass1/`, `pass2/`, `pass2b/` (rerun), `pass2_interp/`
(earlier pass 2 with linear percentiles), `*_stdout.txt`. Scripts: `scripts/t1109_recount.py`, `scripts/t1109_checks.py`,
`scripts/t1109_seed774.py`.

## Reproduction

```sh
cd ~/v/vr
nice -n 10 python3 -I -B -u ~/w712/scripts/t1109_recount.py ~/w712/dl/ivtff ~/w712/results/t1109/pass1
nice -n 10 python3 -I -B -u ~/w712/scripts/t1109_recount.py ~/w712/dl/ivtff ~/w712/results/t1109/pass2 --conv langs=AB rare=yes ext=other tags=all pct=rank
nice -n 10 python3 -I -B ~/w712/scripts/t1109_checks.py ~/w712/dl/ivtff ~/w712/results/t1109
nice -n 10 python3 -I -B ~/w712/scripts/t1109_seed774.py ~/w712/results/t1109
```
