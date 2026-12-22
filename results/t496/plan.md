# T496: hands inside one Currier language

Written before any scoring. Only page counts per hand, section, quire and language were read
(ZL3b `$H $I $Q $L`; file sha256 bf5b6d4a...ccafc, same as the archive copy).

## Counts (Currier B pages with paragraph text)

| Section | Hand 2 | Hand 3 | Hand 5 | Notes |
|---|---:|---:|---:|---|
| Herbal (H) | 20 (D4 E8 F4 G4) | 6 (Q6) | 6 (F4 H2) | testable design |
| Balneological (B) | 19 (M) | 0 | 0 | one hand |
| Text (T) | 4 (M1 N3) | 0 | 1 (H) | too few |
| Cosmological (C) | 3 (N) | 0 | 0 | one hand |
| Pharmaceutical/stars (S) | 0 | 22 (T) | 0 | one hand (+1 page hand @) |

Only the herbal section holds two or more hands in B. "Other" sections hold one hand each in B, so
they are untestable. Everything below is the herbal B design: 32 pages, hand 2 (20) vs hands 3 and
5 pooled (12).

## Hypothesis

Hands 2, 3 and 5 write the same Currier language, but if they are different 15th-century scribes,
each had his own spelling habits at the pen. Their pages then differ in glyph frequencies and
bigrams even when section is fixed.

## Strongest alternative

Quire (topic and plant group). Hand 2 sits in D, E, F, G; hand 3 only in Q; hand 5 in F and H. Five of
six quires hold a single hand, so a page-level difference between hands is also a difference between
quires. Only F holds two hands (4 pages hand 2, 4 pages hand 5).

## Tests (page is the unit)

Pages are the units; each page's words are glyph lists (`vx.glyphs`).

- **T-freq** (frequency): per page, rate of `o` and rate of `a` (count / glyphs on the page).
  Statistic S = t_o^2 + t_a^2, with t the Welch t of hand-2 pages vs hand-3/5 pages. Two-sided by
  construction.
- **T-bigram**: the T459 statistic on pages: mean Jensen-Shannon divergence of page glyph bigrams
  (word edges included) between groups minus the mean within groups (average of the two within means).
  One-sided (larger = more different).
- **Null**: labels permuted among the 32 pages (hand-2 count 20, other 12 kept). 100,000 random
  relabelings (of C(32,12) = 225,792,840), seed fixed. p = (1 + #null >= obs) / (N + 1).

## Decision rule

Two tests, Bonferroni split: each is judged at alpha = .005 (family .01) for "favored", and at .2
for "refuted".

- **Favored**: min(p_freq, p_bigram) < .005, controls passed, and the quire yardstick below does not
  match it.
- **Refuted**: both p > .2 with controls passed.
- **Undecided**: anything else, including a significant p that the quire yardstick matches.
- **Control-failed**: report the control and do not score the Voynich.
- **Untestable**: if the design cannot reach the bar (it can: 225 million relabelings).

## Quire yardstick (fixed now, scored with the primary)

Hand 2 alone spans four quires (D, E, F, G). For each of those quires q, split hand-2 pages into q vs
the other hand-2 pages and compute both statistics and their z against 20,000 page relabelings
inside hand 2 (same sizes). If the primary's z (standardized the same way against its own null) is
not larger than the largest of the four z values in the same test, a quire effect of this size
exists inside one hand, so the hand contrast cannot be told from quire. Then the verdict is at best
undecided.

## Controls, run first, output kept either way

- **Positive (design-matched):** the same 32 real pages. Draw 12 pages at random (seed per draw) as
  the "y" group; in them convert a share f of `o` to `a` (each `o` independently). Score with both
  tests against the 100,000-relabeling null (20,000 for control draws). 20 draws per f = 0, 1, 2, 5,
  10, 20%. Detected = the decision rule's favored threshold: min(p_freq, p_bigram) < .005. Also
  report each test at p < .01. **Passes** if f = 5% detects in at least 16 of 20.
  Caveat noted now: draws all use the same 32 pages, so they are not independent. Random labels
  also spread any real hand or quire signal evenly, which is the intended baseline.
- **Negative:** f = 0 draws (random label on real text) may reach p < .005 at most 1 time in 20, and
  p < .05 at most 2 in 20.
- If the positive control fails, report that and do not score the Voynich.

## Exploratory (labeled; only after the primary)

- Hand 5 vs hand 2 inside quire F (4 vs 4 pages; 70 relabelings, smallest p .014). Cannot reach
  p < .01, so descriptive: observed values and exact p only.
- Hand 2 vs hand 3 (20 vs 6) and hand 2 vs hand 5 (20 vs 6) separately, same statistics and null.
- Direction of the `o` and `a` rate differences by hand.

## Mechanism

A scribe's habit at the pen, such as his spelling of `o` and `a`, would carry across pages he
wrote; planted o to a stands for that habit at 5% of his `o` glyphs.
