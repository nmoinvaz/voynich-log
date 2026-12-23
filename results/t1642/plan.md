# T1642 plan: does the drift reset at each line or build up through the paragraph?

Issue #1245. A new test, not a recount. A scribe who follows the hand's place on the line starts each
line afresh. A scribe who follows writing time (warming up, tiring, pen wear) carries the drift through
the line break, so the A forms (`ch`, `o`, `t`) build up with the glyphs written since the paragraph
began. No decoding: positions of words are measured.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open. The code is
`scripts/t1642.py`.

## Amendment, 2026-12-23 10:21 PST

The coordinator ordered it, before any b_r or b_c of the real GC2a or IT2a was computed. Reason: at the
expected SE of 0.0137, the +.04 plant misses its bar as often as it meets it, and `refuted` cannot be
reached (see Power below).

| Item | As pushed in a056802e | Now |
|---|---|---|
| Plant size in c | +.04 | +.0528 |
| `refuted` band for b_c | -.02 to +.02 | -.03 to +.03 |

The r-only control and everything else stand. The text below is updated to match.

The control run had already started under the pushed rule when the order arrived. It was stopped. It had
written no file, and its printed output (b_c of planted shuffled copies) was not read.

**The new size.** The smallest with a forecast power of at least 97% per copy: (1.960 + 1.881) x SE, with
SE = 0.013732 from `pairs.json`, is 0.052741, rounded up to 0.0528.

## What has been seen

- GC2a: T1607's mid-line D per pair, per Currier language and per hand. So b_r is expected to be above 0.
  No paragraph-cumulative value and no b_c.
- IT2a: the in-line D (T1600 family) and T1615's line rank on the page: `ch` and `o` sit lower, `t` higher.
  Line rank on a page is a relative of c, so IT2a is not blind.
- T1640 (down the page, GC2a) is running apart from this task. Nothing of it has been read here.
- While this plan was written: paragraph and line counts of GC2a and IT2a, and a standard error estimated
  from T1607's committed type counts.

## Inputs

| File | SHA-256 |
|---|---|
| `dl/ivtff/GC2a-n.txt` (decides) | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `dl/ivtff/IT2a-n.txt` (exploratory) | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |

GC2a is rendered in EVA with t442b's GC table, as T1607 did. The word rules are T1600's: drawing gaps and
uncertain spaces split words, `'` is removed, and a word holding `?` or `!` is dropped.

## Units

- **Paragraph.** *Choice:* the `P` loci from the one carrying `<%>` to the one carrying `<$>`, with any
  locator. It enters with at least 3 such lines.
- **Token.** A mid-line word (not first, not last) of a line with locator `@` or `+` and at least 4 kept
  words, as in T1607. `*P` and `=P` lines give no tokens. *Choice:* they still count as lines and glyphs
  of their paragraph. The loader stops unless its mid-line counts over all paragraphs equal T1600's.
- **Twins.** T1607's definition: ch/sh (initial `ch` against `sh`), o/qo (`o...` against `qo...`), t/k (one
  `t` against `k`), each type with at least 30 mid-line tokens. *Choice:* counted again on the tokens of
  this sample, so the lists can differ from T1607's. They are committed before any position is computed.
- **Row.** One token in one twin pair. A word in two twin pairs gives two rows.
- **r.** T1607's rightwardness: word index over words - 1, counting kept words.
- **c.** Glyphs before the token's first glyph, over the paragraph's glyphs. *Choice:* every word of every
  line of the paragraph counts, dropped words and short lines too. A glyph is one unit of T1600's pattern
  (`cth`, `ckh`, `cph`, `cfh`, `ch`, `sh`, else one character; `?` is one).

## Statistic

- y is 1 for the A form and 0 for the B form, minus the mean of its twin pair.
- Least squares of y on r and c with one intercept for each of the three glyph pairs. b_r and b_c are the
  two slopes. b_c decides. *Choice:* this is the issue's text taken literally: y centred within twin, r and
  c centred within glyph pair. Centring r and c within twin too is reported beside it.
- Interval: 1,000 resamples of paragraphs with replacement, `random.Random(1642)`, twin means recomputed in
  each. *Choice:* 95%, from the 25th smallest to the 25th largest value.

## Controls (scored first, GC2a)

- Copy: mid-line words shuffled within each line, edge words and dropped words staying put. Then lines
  shuffled within each paragraph.
- Plant. *Choice:* within each twin pair, A and B labels of rows are flipped so that the chance of the A
  form rises by the plant size s per unit of the variable. For d = s x (x - twin mean of x) and twin A
  share p, a B row with d > 0 flips with chance d / (1 - p), an A row with d < 0 flips with chance -d / p. Words stay in
  place, so r and c do not change. The paragraph's own mix of forms is mostly kept.
- `planted_c`: 20 copies, plant of 0.0528 in c (amended). A copy counts if the b_c interval excludes 0. Bar: at least 18.
- `planted_r`: 20 other copies, plant of 0.04 in r. A copy counts if the b_c interval includes 0. Bar: at least 18.
- Seeds: `1642:<arm>:<k>` for a copy and `1642:<arm>:<k>:plant` for its plant.
- Either bar missed is `control-failed`. No b_r or b_c of the real GC2a or IT2a is then computed.
- *Choice, not deciding:* `planted_r_large`, a plant of 0.12 in r. The issue's +.04 is close to T1607's D,
  which is a gap in mean rightwardness, not a slope. The slope such a D implies is about three times as
  large. This arm shows whether an r drift of that size leaks into b_c.

## Decision

| GC2a pooled result | Verdict |
|---|---|
| a control bar missed | control-failed |
| fewer than 5 twin pairs in any glyph pair | undecided |
| b_c interval above 0 | supported: the forms build up through the paragraph |
| b_c interval includes 0, lies within -.03 to +.03 (amended), and the b_r interval is above 0 | refuted: each line starts afresh |
| anything else | mixed |

*Choice:* the issue says "supported if the b_c interval excludes 0" and names it a build-up. An interval
wholly below 0 is not a build-up, so it is read as mixed here. If that happens, both readings are reported.

A supported result would say the A share rises through a paragraph. It would not say why.

## Power, from counts alone

This sample has 14,001 twin rows. From their type counts, taking the variance of c as 1/12, the expected
SE of b_c is 0.0137 and the half-width of the 95% interval 0.0269.

| Forecast | Before the amendment | After |
|---|---:|---:|
| Power per `planted_c` copy | 83% | 97.0% |
| Chance of at least 18 of 20 `planted_c` copies | under one half | 98% |
| Chance of at least 18 of 20 `planted_r` copies | 92% | 92% |
| Room for b_c inside the band | none | -.0031 to +.0031 |
| Chance of `refuted` when the true b_c is 0 | 0 | about 18% |

`refuted` is now reachable, but only for a b_c very close to 0. A true null lands in `mixed` more often.

## Reported, not deciding

- b_r and b_c for each glyph pair and for Currier A and B (page language).
- *Choice:* the pooled fit with the token's own glyphs left out of the paragraph total (a longer B form
  such as `qo` enlarges its own total); without each paragraph's first line (display lines, F151); and with
  r and c centred within twin.
- All of the above on IT2a, with IT2a's own twin lists.

## Commands

Python 3.14, standard library, `nice -n 10`, at most 2 processes.

```
python3.14 -B -s scripts/t1642.py check
python3.14 -B -s scripts/t1642.py pairs   <dl>
python3.14 -B -s scripts/t1642.py control <dl>
python3.14 -B -s scripts/t1642.py score   <dl>
bash scripts/t1642_repeat.sh <dl> <scratch>
```

The pair lists are committed before `control`, and the control before `score`. Each output is then made
again under `PYTHONHASHSEED` 0 to 4 and compared byte for byte.
