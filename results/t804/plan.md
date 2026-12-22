# T804 · Why are the undecided findings since F705 undecided?

Records audit. No new hypothesis. Nothing is rerun. `findings.csv` and `tasks.csv` are only read.

## Question

For each finding from F705 on whose verdict is `undecided`, why was it not decided, and could another
available reading or more units in the existing files decide it?

## Scope (fixed before the table was built)

- Items: every row of `findings.csv` with id number >= 705 and verdict `undecided` (53 rows).
- Sources per item: its row in `findings.csv`, its task row in `tasks.csv` (rule), its result file.
- Cause classes, one primary and at most one secondary:
  - GATE: the power gate failed, the rule calls the item untestable.
  - BARS: the score lies between the support and refute bars (or just short of a bar).
  - SPLIT: the tests, readings or sections the rule needs disagree.
  - CONTROL: a registered control failed.
  - OTHER: none of these (no plant to gate on, rule had no bar for the observed side, logged verdict
    differs from the rule's literal output, missing source).
- Record: score, bars, gate detection, unit count, readings used.
- Another reading: ZL3b, IT2a and GC2a are already used by most rules. VT0e is Takahashi again (F520),
  RF1b is built from GC and ZL (F520). Only FG2a (202 pages) and CD2a (131 pages) are older, partial readings.
  A reading on the same pages adds no units.
- More units: judged against the book's own totals (all pages, lines or paragraphs are already in).
- Unit estimate, rough, from the gate's own numbers (see README "Unit estimate"). A guide for choosing
  reruns, not a claim.

## What would favor / refute

Not a hypothesis test. The audit counts a cause only when the result file or the finding row carries the
number that puts the item in that class. Where the logged verdict and the rule's literal output differ,
the item goes to OTHER and both are shown.

## Decision rule

No verdict on the Voynich. Output is the table, the counts and the rerun classes (A answered, K knife-edge,
R redesign on existing files, C needs more units than the book holds, D cheap seeds on generated text,
E needs outside data).
