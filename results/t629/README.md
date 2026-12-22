# T629 · Reproducing the partner-leaf comparison

[Rule fixed before scoring](plan.md) · [Results](t629.md)

Run from the voynich-log worktree with standard local checkout paths.

```sh
nice -n 10 python3 -I -B scripts/t629_share.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl
```

The command writes the report to standard output and baseline comparisons to standard error.
Append `--mutate=third-leaf` to remove a third occurrence in the counting fixture. This wrongly
makes the word exclusive to a pair and stops the script before the manuscript loads.

## Data and checks

The source checkout was `816e49d80f5451d258511b551060feb070ea9d41` of voynich-research.
T303 stored scores rather than the synthetic books. The local T289 generator rebuilds the books
using the ZL paragraph layout for B and the S79 spelling operations. The adapter reads four lists
as data from `research/2026-12-19-fabrication/fabriquer.py`. It implements the early S79 edit
choice and line filtering locally. T303's loose-sheet order shuffles sheets within each quire.
Each full-vocabulary sheet score must reproduce its row in [T303](../t303.md) to two decimals.
Agreement to this precision checks the combined procedure without certifying token identity.

The test uses the same sheet map, page distance and prediction functions as T554. The manuscript
vocabulary covers the loaded paragraph text, including pages too short for the distance test.
It does not test words confined to labels or other non-paragraph loci. T303 generates only the
eligible pages. Its control therefore cannot check how excluded short pages affect exclusivity.
The shuffled count comparison holds the original binding-distance curve fixed. Quire and section
groups with only one complete sheet cannot change partners.

## Reading and discrepancy

The manuscript gives a mixed result. Its rare bands cleared the share threshold, but exclusive
types did not clear the residual test. The common band also fell below its threshold. Four of five
positive controls passed both tests. Seed 24 missed the rare-share threshold.

The first attempt to label baseline scores by hand stopped after the main table. The sheet map
contains four sheets without any same-quire, same-section comparison pair outside the sheet.
T292 omits them from every score. The hand table now matches that exclusion and was run separately
with `--baseline-groups`. Both section means agree with [T554](../t554/t554.md).
An independent count using sets of folio numbers for each type also gave 18 exclusive types.
