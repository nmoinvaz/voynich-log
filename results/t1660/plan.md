# T1660 · Sign or letters inside a Latin line

Issue #1263. Base f4ca9b777b46510d849471ce217257e2dd78de1d.
New calibration using Latin transcriptions only. This plan precedes
class counts, position measurements and the shuffle forecast. The
forecast and band will be appended before any observed D.

## Clarifications before measurement

Recorded 2026-12-23 19:04 UTC, before computing any positions.
The coordinator corrected the parenthesis in #1263. Use T1607's
zero-based word index divided by n−1 on the full line, scoring
only inner words. This makes D comparable with the earlier drift.
Glyph midpoint is a diagnostic only.

Recorded 2026-12-23 19:05 UTC, before any class or position
count. The coordinator confirmed all three choices below.

- Use the 121 original ALTO files from T1637's manifest. The
  preliminary inventory included the alternate exports as well.
- Each line has one String. Report line HPOS as a diagnostic if
  scoring is reached. It cannot measure a word's place within a line.
- Either direction counts as drift. Use two-sided p on absolute D
  for the forecast, control and observed test.

Prior exposure consists of the coordinator's raw sign totals and a
structural inventory of file and line formats, tags and Unicode
categories. No class eligibility, rightwardness or observed contrast
has been calculated. Prior sources are T641, T1552, T1637, T1646
and the T1607 plan.

## Data and eligibility

Use the CREMMA Latin files under DATA/t641_CREMMA-Medieval-LAT/src/data.
Check every original digest against T1637. Each folder is one
manuscript. Use T641 main or unlabelled text blocks and default,
main or unlabelled lines. Exclude headings and non-main zones.
Keep physical ALTO lines, including the opening line. Do not join
split words. Keep lines with four or more words.

Casefold, use canonical decomposition and discard combining marks.
Split outside alphabetic or private-use characters as in T1552,
explicitly retaining U+204A, a punctuation-category sign named
in the rule. Keep all five signs inside words. Do not expand
other abbreviations or merge u/v or i/j. Classify words once per
class. Exclude a word from a class if it has both forms of that
class. Allow memberships in distinct classes. The sign and
letter sides obey the same placement constraint.

| Class | Sign | Letters | Match |
|---|---|---|---|
| et | U+204A | et | whole word |
| per | U+A751 | per | anywhere |
| pro | U+A753 | pro | anywhere |
| con | U+A76F | con or com | prefix |
| us | U+A770 | us | suffix |

Exclude the first and last words before building each manuscript's
type histogram. A manuscript × class enters with at least 30 sign
and 30 letter tokens. Freeze all counts, including exclusions,
before extracting any positions or coordinates.

## Statistic and forecast

D within a cell is mean sign rightwardness minus mean letter
rightwardness. Weight by the sum of both token counts, using only
eligible cells. Preserve the same words in each line, with edge
words fixed. Permute the inner words jointly so that overlapping
classes travel together. For the null construct each inner bag
in sorted order, never using its written order. Independently
shuffle each line 10000 times with seed 1660. Skip constant lines
where permutation cannot change the statistic.

For any D use (1 + number of absolute null values at least |D|)
divided by 10001. Use a 1e-12 tie allowance. For each of the 10000
null draws add .03 to its pooled D, equivalent to shifting each
cell by .03. The share with two-sided p strictly below .01 is
forecast power. This follows T1646's shift forecast, keeping the
joint null and ignoring plant noise. Freeze the refutation band
at ±2.5 sample SDs of the pooled null, centered on zero. Below
.97 power stop as control-failed. An empty sample or zero SD
also stops the test without an observed score.

## Positive control and verdict

Only after a passing forecast, generate twenty independent
shuffled copies with a rightward plant in every cell, using
seeds 1660:plant:k starting at zero. Within a line pair single-
membership sign and letter tokens first, then remaining single-
membership tokens with neutral tokens. Assign disjoint pairs in
sorted cell order. Use the same label for every occurrence of
the same type. For each pair, orient the sign rightward or
the letter leftward with calibrated probability, otherwise leave
the random order. This preserves line contents and prevents a
move for one class from changing another. The expected gain at
full orientation per affected token is 1/6 in full-line units,
half the expected distance of two distinct inner slots. Divide
.03 by the cell's full expected gain to get its probability.
Insufficient capacity in any cell fails the control. At least 18
of 20 pooled tests must give two-sided p below .01. Commit and
report the control before scoring. A miss is control-failed.

Support if p < .01. Refute if p > .05 and |D| is at most the
fixed half-band. Otherwise mixed. No threshold changes. If
scored, report token-weighted D by class and manuscript and
repeat descriptively including the last word, keeping the
first excluded and retaining eligible cells. Also report
inner-word glyph midpoints (preceding letters plus half the
word length over total letters ignoring spaces) and line HPOS
as a fraction of page width where available. These cannot
change the call. A drift does not identify its cause.

One worker at niceness 10. Repeat every reached stage and
compare bytes. Use sorted orders and explicit seeds. Check
hash seeds 0–4 if unordered iteration affects any output.

## Frozen null forecast and stopping decision

Added after committing classes at f8425674 and the forecast code
at db7c2bcd. No observed D, glyph coordinates or line HPOS values
were calculated. The null uses sorted interior bags. Centering each
slot at .5 leaves D unchanged because each cell's sign and letter
weights sum to zero.

| Varying lines | Draws | Mean | Sample SD | Exact permutation SD |
|---:|---:|---:|---:|---:|
| 661 | 10000 | −.000062632 | .019518606767329975 | .019525515217289725 |

| Planted shift | Two-sided p bar | Passing | Forecast | Required |
|---:|---:|---:|---:|---:|
| +.03 | < .01 | 1529 | .1529 | .97 |

Frozen refutation band [−.048796516918324935, +.048796516918324935].
The power gate failed. Stop as control-failed without using the
band on any manuscript measurement. Only repeat counts and null
calculations for byte verification.
