# T604 plan: why labels hold so many one-off words (written before any scoring)

## Hypothesis

A scribe who writes a label puts a word down once, beside its picture. Labels are one-offs because each names a different
thing, not because of how the words are spelled. So the label one-offs should be the same kind of word as the one-offs a
size-matched stretch of running text holds: same length, same glyph mix, same internal habits, as findable in running text
and as close to running-text words.

## Strongest alternative

Label words are spelled differently from running text: shorter or longer, other first and last glyphs, a different
glyph-to-glyph habit (h2), or further from every running-text word. Then a size-matched running-text draw cannot reproduce
them. Either outcome can show in these data: the label one-offs are in hand and the null is a sampling distribution.

## Text, sets, null (T599's, imported unchanged)

- `t599_name_syllables.load`, `pools`, `Pool`: ZL3b, text loci only, labels = `L*` loci with every word readable (964 tokens),
  running text = `P*` words (32,280 tokens). Labels draw on all running text. No referent is inferred.
- Label one-offs: word types seen once among the label tokens. Null: 1,000 samples of 964 running-text tokens (without
  replacement), `Random(605)`, one-offs = types seen once in the sample. Same type of object on both sides.
- Words are glyph tuples (`vx.glyphs`).

## Five measures

1. **Length**: mean glyph count of the one-off types. Two-sided.
2. **First and last glyph**: total variation distance (TV) of the one-off types' first-glyph distribution from the reference,
   plus the same for the last glyph (the sum is the measure; components are reported but not scored). Reference = first and
   last glyph distributions pooled over all 1,000 null draws. One-sided (larger = differs).
3. **h2**: conditional entropy of a glyph given the one before, `gates.h2`, one word per line (a separator after each word),
   one-offs in file order. Two-sided.
4. **Found elsewhere**: share of the one-off types that occur in running text. For a sample: in the pool minus the sample.
   Two-sided.
5. **One-edit neighbors**: share of the one-off types with a different running-text type one glyph away (substitute, insert or
   delete one glyph), seen at least once in running text (pool minus the sample for a sample). Two-sided.

Measures 2 and 3 move with the number of one-offs. A label set has about 620 one-offs, a draw about 460. For these two, every
set (labels, each null draw, each control set) is cut to `m` one-offs, `m` = the smallest one-off count among the 1,000
null draws. A null draw is cut once (`Random(6050)`). A scored set is cut 30 times and the 30 values are averaged.
Measures 1, 4, 5 are shares or means and are not cut.

p, two-sided: min(1, 2 x min(share of null >= value, share of null <= value)), each share with +1 in numerator and
denominator. p, one-sided: (1 + null draws >= value) / 1,001.

## Controls (run first, output kept whether they pass or not)

1. **Calibration**: 200 fresh samples of 964 running-text tokens (`Random(6041)`), each scored against the null on each of the
   five measures. p < .05 must occur in 2% to 8% (4 to 16 of 200) on each measure.
2. **Planted**: the label one-off types are replaced by running-text one-offs. A replacement is a pool token drawn at random
   and kept with probability (1 - 963/N)^(count - 1), where count is its type's pool count and N the pool size; this gives
   the type distribution of the singletons in a 964-token sample. Replacements are distinct and not types the label set keeps.
   `Random(6040)`. The planted one-offs are scored like the label one-offs, pool minus themselves. The planted set must show no
   difference at p < .05 on at least 4 of the 5 measures.

Not a gate, reported as power (`Random(6042)`): the label one-offs with their glyphs shuffled inside each word (keeps length
and glyph mix, breaks the rest) and with the last glyph dropped from each word. They show which measures can see a change.

If a control fails, I report it and score no label set.

## Rule (from the issue)

- **Favored** (same kind of words): no measure differs at p < .01.
- **Refuted**: 2 or more measures differ at p < .01. Report which.
- **Undecided**: exactly 1 measure differs at p < .01.
- **Control-failed**: a control above fails.

Abstention: control failure. No exclusions after seeing numbers.

## Limits stated now

- The null draws tokens at random from all running text. Labels sit in particular sections and hands, so a difference could
  come from where labels sit, not from labels. Any section- or hand-matched null is exploratory.
- "Junctions" in the hypothesis text are not a rule measure (one-offs are single words taken out of order). Not scored.
- Labels, images and text loci are different units (archive rule). Nothing here says what a label names.

---

# Addendum v2 (written after the v1 controls failed, before any label set was scored)

## v1 outcome (kept: `controls_v1.json`)

Controls failed, so by the rule above v1 is **control-failed** and the label set was not scored.

| Control | v1 result | Pass |
|---|---|---|
| Calibration, found | 19 of 200 at p < .05 (9.5%) | no |
| Calibration, length / TV / h2 / neighbors | 8 / 6 / 7 / 5 of 200 | yes |
| Planted | differs at p < .05 on length (.018) and found (.006): 2 of 5 | no |
| Power (shuffled glyphs; last glyph dropped) | all 5 measures at p <= .002 | detects |

## Cause (`scripts/t604_diag.py`, `t604_diag2.py`)

- **Planted generator was biased.** It drew 623 distinct types from the singleton distribution. A natural sample has about 463
  one-offs. Forcing more takes rarer types than a sample holds. Even at k = 462 distinct draws the found share was .612,
  against .634 from the exact singleton model (sum of c(n/N)q^(c-1) over types) and from the null.
- **Calibration of `found` is mildly high, not broken.** Over 2,000 fresh samples (seed 8000) p < .05 occurs in 6.5%, inside
  the 2-8% window. A 200-check count for a calibrated test falls outside 4-16 about 2% of the time per measure, more at 6.5%.
  19 is one count draw, not a different rate.

## Changes for v2 (controls only; measures, null, rule unchanged)

1. Planted: each running-text type (not kept by the label set) enters with probability c(n/N)q^(c-1), q = 1 - (n-1)/(N-1),
   the exact chance it is a one-off in a 964-token sample, independently (`Random(6140)`). The planted set then has the natural
   number of one-offs (about 463), not 623. Pass rule unchanged: p < .05 on at most 1 of 5 measures.
2. Calibration: 1,000 fresh samples (`Random(6141)`) instead of 200, to cut count noise. Window unchanged: 2-8% on each measure.
3. Power checks as before.

Verdict language: v1 is the pre-registered result (control-failed). Anything scored under v2 is exploratory, because the
controls were changed after they failed. The label values were not looked at before this addendum.
