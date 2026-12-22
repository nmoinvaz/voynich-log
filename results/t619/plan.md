# T619 · Does the plume still predict the next word within lines of equal q share?

Fixed before running #34 part 1. F398 and T383d2 report a gap of about 11 percentage points in the chance
that the next word begins with q after sh versus ch. A line rich in both could produce such a gap.

## Comparison

Use T383's lines, plume frames and same-line successors across ordinary spaces in ZL3b-n and IT2a-n.
Reproduce the T383d2 frame-only contrast with all slots to within 0.001 of .115 and .112 respectively.
For inference take only words with one ch/sh slot to avoid counting a successor twice. Group by frame
(the same word except for the plume) and Currier section. Then additionally match the **exact fraction**
of all retained words on the line that begin with q, including the successor. This holds the proposed
register constant even when a line has no q. Report page in place of section as a sensitivity check only.

As in T383d2, average within-group differences in next-q fractions (sh minus ch) with harmonic weights
2ab/(a+b) for a sh and b ch. Omit groups missing either mark. Use the exact mean and variance under
uniform independent permutations of the marks within each group. Scale by the null standard deviation
to give z. It measures departure from conditional exchangeability, with no claim of independent pages.
Matching changes the mix of available frames. Report contributing slots, including zero-variance groups.

## Gates and readings

In each transcription shuffle the marks first within frame and Currier section, independently of line
and successor. Use 20 repeats with Python Random(619) per transcription. On each shuffled sample try
two separate plants by turning ch into sh at random.

- For a word-pair link, change 35% before q. Require adjusted z ≥ 3 in at least 18 repeats.
- For a register alone, change 65% on lines with q share ≥ 1/5. Require unadjusted z ≥ 3 and
  adjusted |z| < 3 together in at least 18 repeats.
- Require adjusted |z| < 3 in at least 18 shuffled samples without a plant.

Stop before scoring if any plant or null gate fails. Stop interpretation on a failed T383d2 reproduction.
Favor a residual pair association if both transcriptions give adjusted z ≥ 3. Favor a line register
alone if both give unadjusted z ≥ 3, adjusted |z| < 2 and |adjusted gap| + 2 null SD < .055
(half the reference gap). Otherwise leave undecided. These are two readings of the same pages.
Neither outcome identifies the meaning of a glyph or proves why a scribe used it.
