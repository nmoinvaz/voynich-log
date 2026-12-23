# T1656 · Does the sh/ch contrast differ by space mark?

Issue #1259, base 0e8157d4. Measure only. A comma indicates a reader's
doubt about a boundary. It supplies no direct measurement of pen
motion or physical distance. A stronger link at commas would be
consistent with the proposed pen-flow explanation. It could also
reflect transcription choices or which words occur at such boundaries.

The counts-only protocol and selection were frozen at 5d00c93c,
the twin lists at e2c79f1c, and the forecast calculation at 479c7312.
This plan records the forecast before any real following word was
linked to a twin. No observed q-next gap has been computed.

## Sample

Use DATA/ivtff/ZL3b-n.txt for the decision and IT2a-n.txt for an
exploratory check only if it has doubtful spaces. Input digests
are in types.csv. Follow T1652 for the type list. Use @ and +
paragraph loci with at least four readable words. Split on dots,
commas and drawing gaps. Resolve alternatives to the first reading,
keep brace contents, discard markup and apostrophes and reject
words containing ? or !. Count interior tokens with edges defined
after removal. Require at least 30 occurrences on each side of an
initial ch/sh substitution with identical suffix. Re-list from each
reading separately. Include first words when counting eligible
boundaries. A boundary requires two directly adjacent readable
slots separated by a dot or comma. Never join across excluded
tokens or a drawing. Keep source order. Use page $L for Currier
subgroups. Include other pages in the pooled estimate.

## Statistic and controls

Pool tokens across twins as in T1652. Within each separator class
subtract the fraction starting with q after ch from that after sh.
The contrast is the comma gap minus the dot gap. Bootstrap whole
contributing lines with replacement, keeping their marks and
multiplicities together. Use 1000 draws seeded with 1656 and the
25th smallest and 25th largest estimates. Apply the same method to
Currier A and B separately as diagnostics. Missing denominators
leave a comparison unscored and make a planted copy fail.

The forecast uses the marginal ZL3b q fraction in types.csv, with
no conditioning on a preceding word or a separator. Preserve the
line layout, twin memberships, separators and twin label counts.
In each copy generate independent synthetic binary flags at that
rate and shuffle sh/ch labels within each twin across both marks.
The random streams use 1656:forecast:k starting at zero. Add .10
in expectation to the doubtful sh cell alone. Flip each negative
flag in it with probability .10 divided by that cell's negative
fraction. If the rate would exceed one or a cell is missing, count
a failure. All copies use the same seeded bootstrap line indices.
The outcome is the fraction of synthetic intervals excluding zero.

| Forecast | q baseline | Marginal numerator | Denominator | Planted | Copies | Recovered | Share | Bar |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ZL3b | .166768 | 4379 | 26258 | +.10 | 1000 | 458 | .458 | .95 |

This is a forecast conditional on an assumed baseline and independent
flags. It cannot estimate the real q frequency after either form.
The precommitted stop applies. No real outcomes or control copies
using them may be scored.

For completeness, if forecast power had reached .95, run one arm
with the same label permutation and .10 injection on fixed observed
binary outcomes. Use 1656:plant:k for each copy. At least 18 of 20
intervals must exclude zero. Commit and report this control before
scoring. A missed bar at either step gives control-failed. With
passing controls, support if the ZL3b interval is wholly positive.
Refute if it includes zero and lies within [−.05,+.05]. Otherwise
call mixed. IT2a and language estimates cannot change the call.
No threshold changes after observing any value.
