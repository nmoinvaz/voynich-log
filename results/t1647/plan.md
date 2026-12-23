# T1647 plan: does the build-up reset at each paragraph or run down the whole page?

Issue #1250. A new test, not a recount. T1642 found the A forms (`ch`, `o`, `t`) building up with the
glyphs written since the paragraph began. A habit that follows the paragraph starts again at each
paragraph. A habit that follows the page's writing time carries across paragraphs. No decoding: positions
of words are measured.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open. The code is
`scripts/t1647.py`, which imports T1642's loader, token walk, copy, plant and interval unchanged.

## What has been seen

- T1642 (GC2a and IT2a): b_r and b_c of the two-variable fit, pooled and per pair, with and without first
  lines. b_c is +.070 in GC2a. So b_c is not blind. No fit with a page variable has been computed, and no
  b_g.
- T1615 and T1640 (lines down the page): `ch` against `sh` falls lower on the page. T1632: vowel forms vary
  by page.
- While this plan was written: nothing was counted on this sample. The code was run on toy lines and made-up
  rows only.

## Inputs

| File | SHA-256 |
|---|---|
| `dl/ivtff/GC2a-n.txt` (decides) | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `dl/ivtff/IT2a-n.txt` (exploratory) | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `results/t1642/pairs.json` | T1642's committed twin lists |
| `results/t1642/score.json` | used only for the calibration factor below |

## Units

- **Page.** An IVTFF page (`f85r1` and `f85r2` are two pages). It enters with at least 2 paragraphs of at
  least 3 lines.
- **Paragraph, token, r, c, y.** As T1642. Tokens come from paragraphs of at least 3 lines.
- **Twins.** T1642's committed lists, unchanged, for each file. *Choice:* they are not counted again on this
  smaller sample, so a type may have fewer than 30 tokens here.
- **g.** Glyphs on the page before the token's first glyph, counting from the first paragraph glyph, over
  all the page's paragraph glyphs. *Choice:* every paragraph of the page counts, also those under 3 lines.
  Labels, circles and radii are not paragraph text and count nowhere. *Choice:* paragraphs are taken in the
  file's order, which is assumed to be the writing order.

## Statistic

- Least squares of y on r, c and g with one intercept for each of the three glyph pairs: y centred within
  twin, r, c and g centred within glyph pair, as T1642. The code checks that with two variables it gives
  T1642's fit.
- Interval: 1,000 resamples of pages with replacement, `random.Random(1647)`, twin means recomputed in each.
  95%, from the 25th smallest to the 25th largest value.

## Power precheck (first, before any fit on the manuscript)

It uses positions and each twin's A and B counts. No slope is fitted.

- *Choice:* design standard error = the sandwich M^-1 B M^-1. M sums x x' over rows with x = (r, c, g)
  centred within glyph pair. B sums s2 v v' with v centred within twin and s2 = a(n-a)/n^2, where a of the
  twin's n rows are A forms.
- *Choice:* forecast SE = design SE x factor. The factor is T1642's bootstrap SE of b_c (its 95% half-width
  over 1.96) over the same design formula on T1642's own sample and two variables. It carries the clustering
  that counts cannot show. The power without the factor is printed beside it.
- Power for +.055 = Phi(.055/SE - 1.96) + Phi(-.055/SE - 1.96).
- Gate: the GC2a power for b_c and for b_g are each at least .90, that is, SE at most .01697. The other
  slope's interval includes 0 in 95% of copies by construction, above the 90% asked.
- A missed gate is `control-failed`. No control and no fit on the manuscript is then run.

## Controls (scored before the manuscript, GC2a)

- Copy: mid-line words shuffled within each line, lines shuffled within each paragraph (both T1642's
  `copy_of`), then paragraphs shuffled within each page, `random.Random("<seed>:paragraphs")`.
- Plant: T1642's `plant`, +.055 per unit of the variable, within each twin pair.
- `planted_c`: 20 copies. A copy passes if the b_c interval excludes 0 **and** the b_g interval includes 0.
  Bar: at least 18.
- `planted_g`: 20 other copies. A copy passes if the b_g interval excludes 0 **and** the b_c interval
  includes 0. Bar: at least 18.
- *Choice:* "gives both in at least 18 of 20" is read per copy. The two counts are also printed apart.
- *Choice, not deciding:* `null`, 20 copies with no plant, counting intervals that exclude 0.
- Seeds: `1647:<arm>:<k>` for a copy and `1647:<arm>:<k>:plant` for its plant.
- Either bar missed is `control-failed`. No fit of the real GC2a or IT2a is then run.

## Decision (GC2a, all lines, pooled)

| Result | Verdict |
|---|---|
| power precheck or a control bar missed | control-failed |
| fewer than 5 twin pairs with both forms in any glyph pair | undecided |
| b_c interval above 0 and b_g interval includes 0 | supported: the habit resets at each paragraph |
| b_g interval above 0 and b_c interval includes 0 | refuted: the habit runs down the page |
| anything else | mixed |

*Choice:* "signs as T1642" means a build-up is a slope above 0. An interval wholly below 0 where the rule
asks for "excludes 0" is read as mixed. If that happens, both readings are reported.

A supported result would not show why the habit starts again. A null b_g would not show that nothing runs
down the page at sizes below what the control can see.

## Reported, not deciding

- Each glyph pair, and Currier A and B pages.
- The same without each paragraph's first line (c and g keep their totals).
- All of the above on IT2a, with IT2a's own twin lists.

## Commands

Python 3.14, standard library, `nice -n 10`, at most 2 processes.

```
python3.14 -B -s scripts/t1647.py check
python3.14 -B -s scripts/t1647.py power   <dl>
python3.14 -B -s scripts/t1647.py control <dl>
python3.14 -B -s scripts/t1647.py score   <dl>
bash scripts/t1647_repeat.sh <dl> <scratch>
```

The precheck is committed before `control`, and the control before `score`. Each output is then made again
under `PYTHONHASHSEED` 0 to 4 and compared byte for byte.
