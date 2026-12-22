# T653 · Agreement on the first glyph of a word (#262)

Do three readings disagree more on initials at the margin? Use ZL3b-n as the
line inventory for Currier A and B. Match paragraph-text loci in IT2a-n and
GC2a-n by page and numeric line ID, ignoring differences in paragraph flags.
Use T442's IVTFF tokens and T637's pooled conversion for GC. Retain lines with
equal nonzero word counts in all three **before** dropping unreadable words.
Keep position indices fixed. A legible later word never replaces a missing
first word in the agreement test.

Use T632's EVA glyph tokenizer, including ch, sh and bench gallows. As in
T637 a word is readable if it is entirely a-z after conversion. Require all
three words readable to compare a position. Require a comparable opening and
at least one comparable later word per test line. Count initial positions
and remaining positions separately through filtering. Report missing loci,
unequal counts, exclusions and retained fractions by section. Agreement
means exact identity of the first glyph across the three readings.

## Controls before real agreement

Use the same alignment and statistic on three copies of ZL. Require perfect
agreement in both position groups. Use the ZL self-aligned sample for
20 paired controls, Random(653). In one copy change a simple random sample
without replacement of 5% of eligible openings (nearest integer), then in a
fresh copy 5% of eligible positions across all words. Draw a different glyph
from the empirical line-opening distribution in that section, conditioning
out the old glyph. Require a drop of at least four percentage points in
20/20 opening-only trials and an absolute gap below two points in at least
18/20 all-position trials. Test synthetic missing positions, unequal lengths,
multiletter initials and a known gap. Stop on a failed control. Retain
deliberate errors.

## Decision

Pool A and B for the decision and show each separately. Subtract the fraction
agreeing among all comparable later words from that among comparable first
words. Bootstrap whole contributing pages with replacement 2,000 times,
Random(653) restarted per table row, same number of pages, pooling position
counts anew. Give 2.5th and 97.5th percentiles with linear interpolation.
Less reliable if the observed gap is at most −5 percentage points and the
interval excludes zero. As reliable if the whole interval lies within
[−3,+3] points, otherwise undecided.

For the secondary check use later lines in T632's ZL paragraphs, retaining
only test lines with unanimous openers. Report each of y, t and ch as the
fraction of ZL words with that initial which open their line. Require all
six shares within 20% relative of T632's full ZL values. Reproduce T632
reference counts first. Separately show test lines before unanimity, plus
unanimous original openings without the equal-count condition, to distinguish
selection by word count from selection by glyph agreement. These descriptive
rows cannot change either rule. The readings share pages and GC's conversion
depends on ZL and IT2a. Agreement is not a measure of ground truth.
