# T1294 · Conjugate leaves outside the herbal quires (#897)

Push this plan before counting. Start from voynich-log
`7db959f000f63996e5ed7170442ced105b76c140`. Copy the T1286 method
from `a10d7e253ee0074576fcfe14fd0f8308c5d5cca1` on the #889 branch.
The changes are the nonherbal units, paragraph coverage on each side
and the minimum of five matched pairs per reading. Retain T1286's
seeds, reader, matching, control, statistic, null and decision cutoffs.

Use `scripts/t442_ivtff.py` with `~/Source/voynich-log/dl/ivtff/`.

| File | SHA-256 |
|---|---|
| ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| IT2a-n.txt | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |

## Selection

Use ZL3b headers for both readings. Take the complement of the quire
set scanned by T1286. Exclude every quire containing any `$I=H` page,
including mixed quires. Require known nonherbal illustration codes
on all panels and a single known Davis hand H and Currier language L
throughout each leaf. Do not infer missing tags.

Group panels by physical leaf (`$Q`, `$F`) and sheets by (`$Q`, `$B`).
Check folio numbers and sheet codes across panels. The front end starts
at a, the back end at z and sheet numbers run inward from 1. Rank
surviving leaves in increasing F order within quire before selection.
Verify numeric folio order. Distance is absolute rank difference.
Do not impute missing leaves. Keep numbered panels together. As in
T1286, omit the named Rosettes view. Require both numbered folio sides.

On each side separately, require at least one usable paragraph token
across its panels in the reading under test. Pool all its P loci in
page order, recto then verso. Use T442 primary alternatives and ligature
contents, split on dots, commas and drawing gaps, and keep only whole
tokens matching `[a-z]+`. Exclude labels. Record per-side token totals,
source header lines and exclusions. Check the changed selection on
fixtures including mixed quires, a foldout and a side without text.

## Matching and controls

Pair leaves within quire, hand and language. Equal B gives conjugates.
Match each to all different-B pairs at the same distance within that
stratum, allowing shared leaves. List unmatched conjugates and omit
them from D. Record pairs by quire, distance, hand and language.
If either reading has fewer than five matched conjugates, report
undecided for lack of units and withhold observed scores.

For each matched conjugate subtract its comparator mean from its raw
word-count cosine. D is the unweighted mean of these differences.
For each of 20,000 draws independently substitute one uniform comparator
per target, retaining the pool means. Compare unrounded averages using
stable sums. For each inclusive tail use (count + 1) / 20,001.

Before any observed score, run 20 plants in each reading with matched
pairs. Start each trial from the original tokens. For every eligible
conjugate, even if unmatched, choose a recipient leaf by fair coin.
Replace 5% of its positions rounded half up, sampled without replacement,
with uniform draws with replacement from the original partner. Recompute
the vectors and pools with fixed membership. Run the same test on each
plant with fresh draws. Use Python Random, folio-sorted pairs and strata
sorted by quire, distance, hand and language. Use T1286 base seeds
1286000 for ZL3b and 1287000 for IT2a. Add trial number (1–20) for
planting, 100 plus trial number for its null and 100 for the observed null.

Report controls before scoring. With sufficient units require upper
p < .01 in at least 16 of 20 trials in each reading. Otherwise report
control-failed without observed scores. After both gates pass, support
if D > 0 and upper p < .01 in both, refute if D <= 0 and upper p > .5
in both, otherwise leave undecided. Repeat all authorized calculations
and compare files byte for byte. Use only the standard library, serially.

The readings share physical leaves. The control tests detection on the
augmented corpus. Neither control nor score identifies writing order.
No hand or language subgroup test is planned.
