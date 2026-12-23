# T1659 plan: does the build-up reset at each paragraph or run down the whole page?

Issue #1262. A new test, not a recount: the powered redesign of T1647, which ended `control-failed`. A habit
that follows the paragraph starts again at each paragraph. A habit that follows the page's writing time
carries across paragraphs. No decoding: positions of words are measured.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What is kept and what changes

`scripts/t1659.py` calls `scripts/t1647.py` unchanged for the pages, tokens, twins, variables r, c and g,
least-squares fit, 1,000-resample page bootstrap (`random.Random(1647)`), the copy, the plant, the score and
the verdict. [T1647's plan](../t1647/plan.md) defines them. Three changes, from the issue:

1. The plant is +.07, not +.055.
2. Each control arm needs only its own planted slope's interval to exclude 0, in at least 18 of 20 copies.
   The other slope's spill is counted and reported, not deciding.
3. The power forecast, from T1647's measured slope standard errors, must give each arm at least .97 per copy.

*Choice:* the copies are new. Their seeds are `1659:<arm>:<k>` and `1659:<arm>:<k>:plant`, since T1647's
copies have been seen. The `null` arm (20 copies, no plant) is kept, not deciding.

## What has been seen

- T1642 and T1648: b_c is +.070 in GC2a in the two-variable fit. So b_c is not blind.
- T1647: its control, on shuffled and planted copies, at +.055. Its `score` was never run.
- No fit with a page variable has been run on GC2a or IT2a. While this plan was written, only T1647's
  committed control and precheck files were read, and the code was run on toy lines and made-up rows.

## Inputs

| File | SHA-256 |
|---|---|
| `dl/ivtff/GC2a-n.txt` (decides) | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `dl/ivtff/IT2a-n.txt` (exploratory) | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `results/t1642/pairs.json` | T1642's committed twin lists |
| `results/t1647/control.json`, `power.json` | the measured and forecast standard errors |

## Power forecast ([power.md](power.md))

Power = Phi(.07/SE - 1.96) + Phi(-.07/SE - 1.96).

*Choice:* the deciding SE is the mean, over the 20 copies of T1647's arm, of the planted slope's 95%
half-width over 1.96. It is what the bootstrap measured. Three other readings are printed beside it.

| Arm | SE (decides) | Power per copy | Chance of at least 18 of 20 |
|---|---:|---:|---:|
| `planted_c` | .01401 | .9988 | 1.000 |
| `planted_g` | .01598 | .9922 | .9995 |

The gate passes. One other reading would not: with the widest of the 20 `planted_g` intervals
(SE .01907) the power is .9565, under .97. That reading takes the single worst copy, so it does not decide.

The enough-twins condition is T1647's: GC2a has 19, 23 and 25 twin pairs with both forms (ch/sh, o/qo, t/k).

## Controls (scored before the manuscript, GC2a)

- `planted_c`: 20 copies. A copy passes if the b_c interval excludes 0. Bar: at least 18.
- `planted_g`: 20 other copies. A copy passes if the b_g interval excludes 0. Bar: at least 18.
- Either bar missed is `control-failed`. No fit of the real GC2a or IT2a is then run.

## Decision (GC2a, all lines, pooled)

| Result | Verdict |
|---|---|
| power forecast or a control bar missed | control-failed |
| fewer than 5 twin pairs with both forms in any glyph pair | undecided |
| b_c interval above 0 and b_g interval includes 0 | supported: the habit resets at each paragraph |
| b_g interval above 0 and b_c interval includes 0 | refuted: the habit runs down the page |
| anything else | mixed |

As T1647, a build-up is a slope above 0. An interval wholly below 0 where the rule asks for "excludes 0" is
read as mixed. If that happens, both readings are reported.

A supported result would not show why the habit starts again. A null b_g would not show that nothing runs
down the page at sizes below what the control can see. With the spill not deciding, the control shows that
each slope can be detected, not that a habit in one variable stays out of the other.

## Reported, not deciding

- Each glyph pair, and Currier A and B pages.
- The same without each paragraph's first line (c and g keep their totals).
- All of the above on IT2a, with IT2a's own twin lists.

## Commands

Python 3.14, standard library, `nice -n 10`, one process.

```
python3.14 -I -B scripts/t1659.py check
python3.14 -I -B scripts/t1659.py power
python3.14 -I -B scripts/t1659.py control <dl>
python3.14 -I -B scripts/t1659.py score   <dl>
bash scripts/t1659_repeat.sh <dl> <scratch>
```

The forecast is committed before `control`, and the control before `score`. `score` is then made again under
`PYTHONHASHSEED` 0 to 4, the forecast and control under seed 0, and all are compared byte for byte.
