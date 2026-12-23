# T1284: a positional template on Herbal A pages, with 20,000 exchanges (issue #887)

## Verdict: refuted

Herbal A has no template types in ZL3b or in IT2a, and both deciding controls pass. No word type
on at least 19 of the 95 Herbal A pages keeps its relative height on the page more tightly than
within-page exchanges allow, after BH at .01.

This covers height as line index over the page's line count, with paragraph first lines dropped.
The planted word sat at one exact height, so the control shows that a fixed slot would be found.
It does not show how loose a preference the test can still find.

## Herbal A

| Reading | Pages | Types tested | Template types | More than, of 200 draws | Source |
|---|---:|---:|---:|---:|---|
| ZL3b | 95 | 47 | 0 | 0 | `run1/verdict.txt:1` |
| IT2a | 95 | 46 | 0 | 0 | `run1/verdict.txt:2` |

The five types closest to passing in each reading. None passes. Spread is the variance of relative
height.

| Reading | Type | Pages | Occurrences | Spread | p | BH p | Source |
|---|---|---:|---:|---:|---:|---:|---|
| ZL3b | qoky | 20 | 23 | .0384 | .0072 | .27 | `run1/herbal_ZL3b.csv:39` |
| ZL3b | d | 20 | 29 | .0440 | .0116 | .27 | `run1/herbal_ZL3b.csv:18` |
| ZL3b | aiin | 25 | 33 | .0526 | .0327 | .51 | `run1/herbal_ZL3b.csv:2` |
| ZL3b | r | 26 | 33 | .0546 | .0471 | .55 | `run1/herbal_ZL3b.csv:42` |
| ZL3b | shor | 25 | 37 | .0586 | .0628 | .59 | `run1/herbal_ZL3b.csv:46` |
| IT2a | qoky | 20 | 24 | .0430 | .0163 | .70 | `run1/herbal_IT2a.csv:37` |
| IT2a | chodaiin | 19 | 20 | .0492 | .0648 | .70 | `run1/herbal_IT2a.csv:8` |
| IT2a | r | 23 | 26 | .0518 | .0664 | .70 | `run1/herbal_IT2a.csv:40` |
| IT2a | ol | 33 | 51 | .0640 | .1073 | .70 | `run1/herbal_IT2a.csv:30` |
| IT2a | shol | 41 | 68 | .0644 | .1241 | .70 | `run1/herbal_IT2a.csv:44` |

## Non-herbal Currier A draws

| Reading | Pool pages | Pages per draw | Template types per draw: min | mean | max | Source |
|---|---:|---:|---:|---:|---:|---|
| ZL3b | 19 | 95 | 15 | 28.1 | 46 | `run1/draws_ZL3b.csv:2-201` |
| IT2a | 19 | 95 | 13 | 24.6 | 43 | `run1/draws_IT2a.csv:2-201` |

**Do not read these counts as a template on non-herbal pages.** Each draw repeats 19 pages to make 95,
and the copies share heights, which the exchange does not mimic. `plan.md` expected this. The
exploratory check below finds no template type on the same 19 pages tested once.

The comparison was therefore unfair to Herbal A and could not have supported it unless its count
beat these. It did not bear on this verdict, since Herbal A has no template types.

## Controls

| Control | Result | Needed | Outcome | Source |
|---|---:|---:|---|---|
| Planted word, ZL3b | 20 of 20, BH p .0023 to .0024 | 16 | pass | `run1/controls.txt:1`, `run1/controls_plant_ZL3b.csv:2-21` |
| Planted word, IT2a | 20 of 20, BH p .0023 to .00235 | 16 | pass | `run1/controls.txt:2`, `run1/controls_plant_IT2a.csv:2-21` |
| Macer (76 notices) | 3 of 99 types: `gradus`, `si`, `uel` | 1 | pass | `run1/controls.txt:3`, `run1/controls_macer.csv:31,85,96` |
| Dioscorides (582 chapters), information only | 4 of 42 types: δύναμιν, καὶ, σὺν, τε | not deciding | none | `run1/controls.txt:4`, `run1/controls_dioscorides.csv:105,109,118,119` |

The control files were pushed (2aea7a99) and posted on #887 before the manuscript was scored.

## Exploratory, beyond the rule

Added after the scores were seen, to read the draw counts above. The 19 non-herbal Currier A pages,
tested once each with no copies:

| Reading | Pages | Types tested | Template types | Smallest BH p | Source |
|---|---:|---:|---:|---:|---|
| ZL3b | 19 | 108 | 0 | .48 | `run1/exploratory_other_ZL3b.csv` |
| IT2a | 19 | 106 | 0 | .13 | `run1/exploratory_other_IT2a.csv` |

A type needs only 4 of these 19 pages to be tested, so this is a weak test with no control of its
own.

## Commands

From the worktree root. Each pair ran side by side, on 4 processes in all, at nice 10.

```
for n in 1 2; do scripts/t1284_run.sh results/t1284/run$n controls & done; wait
for n in 1 2; do scripts/t1284_run.sh results/t1284/run$n score & done; wait
for n in 1 2; do nice -n 10 python3.14 -I -B scripts/t1284_exploratory.py ~/Source/voynich-log/dl results/t1284/run$n; done
for f in results/t1284/run1/*; do cmp "$f" "results/t1284/run2/$(basename "$f")"; done
```

| Step (each run) | Exit | Source |
|---|---:|---|
| checks | 0 | `run1/exit_codes.txt:1` |
| controls ZL3b | 0 | `run1/exit_codes.txt:2` |
| controls IT2a | 0 | `run1/exit_codes.txt:3` |
| latin | 0 | `run1/exit_codes.txt:4` |
| gate | 0 | `run1/exit_codes.txt:5` |
| score ZL3b | 0 | `run1/exit_codes.txt:6` |
| score IT2a | 0 | `run1/exit_codes.txt:7` |
| verdict | 0 | `run1/exit_codes.txt:8` |
| exploratory | 0 | run by hand |

`cmp` exited 0 for all 14 files of the two runs, so they are byte-identical. Python 3.14, standard
library only, `-I -B`.
