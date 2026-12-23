# T1282: a positional template on Herbal A pages (issue #885)

## Verdict: control-failed

Both deciding controls failed, so the manuscript was not scored. Whether Herbal A pages share a
positional template is not answered, in either direction.

## Controls

| Control | Result | Needed | Outcome | Source |
|---|---:|---:|---|---|
| Planted word, ZL3b | 0 of 50 found | 40 | fail | `run1/controls.txt:1` |
| Planted word, IT2a | 0 of 50 found | 40 | fail | `run1/controls.txt:2` |
| Macer (76 notices) | 0 of 99 types | 1 | fail | `run1/controls.txt:3` |
| Dioscorides (582 chapters), information only | 0 of 42 types | not deciding | none | `run1/controls.txt:4` |

## Why they failed

The smallest p from 1,000 exchanges is 1/1001. With m tested types, BH needs at least m / 10.01
types at that p before any of them passes .01. `plan.md` states this before the first count.

| Set | Types tested (m) | Needed at the smallest p | At the smallest p | Smallest BH p | Source |
|---|---:|---:|---:|---:|---|
| Planted runs, ZL3b | 46 to 48 | 5 | planted word in 50 of 50 | .046 to .048 for the planted word | `run1/controls_plant_ZL3b.csv:2-51` |
| Planted runs, IT2a | 46 to 47 | 5 | planted word in 50 of 50 | .046 to .047 for the planted word | `run1/controls_plant_IT2a.csv:2-51` |
| Macer | 99 | 10 | 4 | .0247 | `run1/controls_macer.csv:12,31,85,96` |
| Dioscorides | 42 | 5 | 4 | .0105 | `run1/controls_dioscorides.csv:5,9,18,19` |

The planted word had 0 hits in all 100 plants. It was on 28 of 95 pages. So the plants failed on
the correction over the family, not on a weak planted signal.

Macer's four types at the smallest p are `cum`, `gradus`, `si` and `uel`. `gradus` has by far the
lowest variance of the four (.0062). Dioscorides' four are δύναμιν, καὶ, σὺν and τε.

## Scoring

Not run, as the rule requires. There are no template types, page coverage, spread, p or BH values
for ZL3b or IT2a, and no non-herbal comparison.

## Sets

| Reading | Pages | Paragraph lines | Herbal A units | Non-herbal Currier A units | Source |
|---|---:|---:|---:|---:|---|
| ZL3b | 227 | 4130 | 95 | 19 | `run1/checks.txt:1` |
| IT2a | 225 | 4118 | 95 | 19 | `run1/checks.txt:2` |

## For a redesign (exploratory, beyond the rule; arithmetic only, nothing run)

- A lone type with 0 hits passes BH .01 among 48 types once there are at least 4,800 exchanges.
  Among 99 types it takes at least 9,900.
- Only 19 non-herbal Currier A pages qualify, against 95 Herbal A pages. A size-matched draw has
  to repeat pages (the planned rule) or cut Herbal A down to 19. The second is the cleaner test.
- Macer's and Dioscorides' BH values above show how close they came at 1,000 exchanges. They do
  not show that either would pass with more.

## Notes

- `lecture_macer.tsv`, named in the issue, holds no notice text. Macer was read from
  `research/2026-11-18-opcheor-paralleles/latin/vers.tsv` in the research checkout, as T081 did.
- Dioscorides chapters nest in the XML. Each chapter's text excludes its nested chapters, which
  are counted as their own chapters.

## Commands

From the worktree root:

```
scripts/t1282_run.sh results/t1282/run1
scripts/t1282_run.sh results/t1282/run2
for f in results/t1282/run1/*; do cmp "$f" "results/t1282/run2/$(basename "$f")"; done
```

| Step (each run) | Exit | Source |
|---|---:|---|
| checks | 0 | `run1/exit_codes.txt:1` |
| controls ZL3b | 0 | `run1/exit_codes.txt:2` |
| controls IT2a | 0 | `run1/exit_codes.txt:3` |
| latin | 0 | `run1/exit_codes.txt:4` |
| gate | 0 | `run1/exit_codes.txt:5` |
| score | not run | `run1/exit_codes.txt:6` |
| verdict | 0 | `run1/exit_codes.txt:7` |

`cmp` exited 0 for all 8 files of the two runs, so they are byte-identical. Python 3.14, standard
library only, `-I -B`, at most 2 processes at nice 10. One run takes about 24 s.
