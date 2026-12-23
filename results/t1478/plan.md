# T1478 · Untouched page heads

Base e1327ecb5648ef0e53f30c7ce626654e4f9696e0. I did not write
T422. I ran T1455 on T418a. I will use none of that code. Pre-count
sources are #1081, results/t422c/t422c.md, results/t418a/t418a.md,
tasks.csv:419,423 and findings.csv:481. Push this plan, commit toy
checks, then commit a blind pass before opening the historical code
or dependencies. No manuscript difference will be calculated.

## Targets

All five counts and each member of each untouched list at
results/t422c/t422c.md:5–8 decide. Check identities exactly, without
requiring a particular display order.

| Text | Layout | Pages | Heads | Used | Untouched | Both sides left |
|---|---|---:|---:|---:|---:|---:|
| ZL | A | 114 | 114 | 108 | 6 | 3 |
| ZL | B | 82 | 82 | 72 | 10 | 1 |
| IT2a | A | 114 | 114 | 108 | 6 | 3 |
| IT2a | B | 82 | 82 | 72 | 10 | 1 |

* A in both readings — f102r2, f102v2, f89r2, f89v2, f90r2, f90v2.
* B in both readings — f116r, f57r, f85r1, f85r2, f86v3, f86v4,
  f86v5, f86v6, f95r2, f95v2.

Check T418a's implied leaf counts separately against its lines 14–17
as diagnostics. Its other scores are outside this recount.

| Source | Quantity | Target | Decision |
|---|---|---:|---|
| T418a:3 | Minimum paragraph length | 2 | rule |
| T418a:14–17 | Leaves A / B per text | 54 / 36 | diagnostic |
| T422c:10 | B heads for the control | 10 | deciding |
| T422c:10 | Latin pours into ZL | 20 | deciding |
| T422c:10 | Plant q | .08 | deciding |
| T422c:10 | Mean increase | +.0117 | deciding |
| T422c:10 | One-sided p cutoff | .05 inclusive | deciding |
| T422c:10 | Hits / pours, minimum | 3 / 20, 10 | deciding |
| T422c:12 | Gate, manuscript contrast, call | failed, skipped, undecided | deciding |

F480 repeats B total 82, used 72, left 10, mostly panels, one
remaining pair, 3 hits in 20 against 10, failed power, no contrast
and undecided. Check each repeat including the evidence and control
fields as deciding. Earlier leads and the parent tests' interpretations
are outside scope.

## Blind implementation

Read DATA/ivtff/ZL3b-n.txt and IT2a-n.txt in file order. Take A/B
from the header, numbered panels separately, nonempty P lines.
Choose the first bracket alternative. Treat commas, dots and drawing
gaps as separators, remove tags, keep letters in braces and accept
lowercase words. Read cth, ckh, cph, cfh, ch, sh as units before
single glyphs. Split paragraphs at page changes, @, <%> and after
<$>. Provisionally use the first paragraph with at least two lines,
keeping a page count before the length filter. Save exact loci.

For T418a initially pair by layout and folio number, taking the
unsuffixed side or first numbered panel on each side. Reserve other
panels and unmatched sides. Count pairs in the remainder by folio
number with at least one recto and one verso. Check panel identities
and side counts. Never treat readings as independent leaves.

For the blind control locate local Latin, normalize to lowercase
letter words, preserve ZL B line capacities and pour from seeded
random circular offsets. Provisionally use the p/f share of characters
on each head. On each untouched recto head, with probability .08
give its first word a p initial. Record the mean added share and
compare unpaired recto and verso means by a one-sided permutation
of side labels, provisionally 10000 draws per pour and seed 1478.
A paired sign test with one pair cannot yield the reported detections.
Use only synthetic differences. If the exact rules differ, log each
change with its effect and judge under the reviewed convention.

## Precision and decision

Counts, identities, plant settings, thresholds and fixed denominators
are exact. Use the actual trial and inner draw counts found in review.
For hits use a half-hit plus four times the SE of the difference.
With equal n use sqrt(n p (1−p)) per count, with each p its observed
rate. Combine the two SEs in quadrature. If either rate is zero, one
or 1/(n+1), use (target hits + own hits + 1)/(target n + own n + 2)
for both p values. For unequal n compare rates on the target-count
scale. A one-hit gate crossing inside that tolerance is judged by the
same simulation rule. State the actual gate in all cases. A changed
gate further from the threshold or an incompatible call fails.

The printed mean increase must round to four decimals (half unit
.00005). Also report a simulation diagnostic using four times the
quadrature sum of mean SEs plus .00005, taking the sample SD across
pours divided by sqrt(n) and scaling the target SE to its draw count.
The diagnostic does not replace the printed-mean check. For order
dependence run hash seeds 0 through 4, publish the range and judge
distance to the range with the same tolerances. Report any gate
instability. Use the historical loader if required to match the
record, showing the committed loader alongside it.

Supported if all deciding checks pass and the gate and call follow.
Refuted on a deciding failure with a concrete example. Undecided if
a required check cannot run. Require toy checks passing, mutations
exiting one and byte-identical reruns. Use one process at niceness 10.
