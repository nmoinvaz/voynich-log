# T1305 · Independent recount of T751 (#908)

Base `bf40045f9d76e6dc7bb81651656e25f3e88b583c`. Push before any count.
Use only T751 plan, gate, README, tables and F841 to specify this pass.
Use Python 3.10 standard library, serial at nice 10. No original
implementation, JSON or logs before committing the blind count. Never
import or execute the reviewed implementations. No decoding.

## Blind reconstruction

- Use cached IVTFF ZL3b-n, IT2a-n and GC2a-n, mapping GC to EVA via
  the existing pooled T442 data. Inventory ZL P loci including pages
  without A/B. Match page including panel and numeric line. Use ZL
  section L for A and B. Keep file order. Reject duplicate keys.
- Take primary alternatives and retain ligature contents. Strip inline
  markup. Commas are doubtful, dots certain. Treat drawing gaps as
  barriers. For matching, require nonempty fully readable words on
  both lines and no drawing gap. Parse ckh, cth, cph, cfh, ch and sh
  as single glyphs before remaining lowercase letters, per word.
  Compare concatenated glyph tuples. Count a join at a ZL division
  absent in IT and a cut at an internal ZL offset divided in IT.
  Use all other adjacent readable words without a drawing break for
  the full ZL and GC reference rates in the same section. Do not
  restrict GC to matched lines.
- Provisional zero-based class order is left y, n, r, l, s, o, m/g,
  other and right o, ch/sh, gallows, q, d, a, l/r, other. Gallows
  include k t p f and their compound forms. Assign unlisted glyphs to
  other. The report does not identify the order or full membership.
- Test boundaries, unknown words, class mapping, ties, exchange totals,
  inclusive tail, checkerboard and gate threshold on synthetic cases.
  Run plants before observed correlations. Preserve a failed gate.
  Use both probabilities times the parity weight on each real gap,
  normalized by the sum of weights so totals match in expectation.
  Use Random(1751000+c), initially c=1 through 20, drawing doubtful
  flags then joins in separate passes. Reset Random(751) per null.
- Use 10,000 independent exchanges per test preserving each line's
  total. Sample flagged slots uniformly without replacement. Filter
  classes after exchange. Compute Pearson correlation of midranks of
  rates on classes with at least 30 positions in both vectors. Include
  zero numerators. Use the inclusive upper tail with one added to both
  numerator and denominator. Report all three samples, references,
  internal cuts and the post hoc period-only test. For periods compare
  with the matched doubtful rate over all gaps. Exchange only within
  the restricted pool. Record the expected exchange share per class.
- Detection requires p < .05. Require 16 of 20 for a testable result.
  Use only the pooled matched test for T751's call. If untestable,
  all observed comparisons remain descriptive. Commit the blind pass.
  Then inspect the implementations for omitted conventions. Recompute
  independently under those conventions, retain the blind results and
  document effects in unstated.csv. Verify byte identity of two runs.

## Decisions and tolerances

Deciding rows are the reported frame and All inventory, all pooled
matched class identities, ZL counts, doubtful and join rates, the
pooled matched rank, null mean and upper p, the GC comparison in F841,
the checkerboard probabilities, number of trials, detection count,
threshold and call. Also check the pooled period-only rank and null
in F841 as deciding reproduction rows, retaining their post hoc label.
Check all repetitions in the reports. Other table entries, including
individual plant draws, other reference and internal rates and A/B
splits, are diagnostics. Supported if every deciding row passes under
the reviewed conventions. Refuted on a deciding mismatch with a
concrete example. Undecided if a required check cannot run.

- Exact inventories, integer counts of observed events, category labels,
  deterministic decisions and fixed thresholds require equality. Rates,
  scales and rank correlations use rounding to their displayed decimals
  (nearest, ties to even at machine precision). Individual fixed-seed
  plant totals and ranks are checked at reported precision. A count of
  detections across random plants uses the sampling rule below.
- Each null mean and any mean exchange share use 3 times the sample
  standard deviation of that statistic across my draws divided by
  sqrt(draws), in the published units. For an upper p use
  3 sqrt(p(1-p)/N) with my plus-one p and N exchanges. For a detection
  count use 3 sqrt(n f(1-f)) with n plants and my detected fraction f.
  These are row-specific Monte Carlo tolerances. Compare after rounding
  my estimate to the precision printed for that occurrence so a printed
  value cannot fail from quantization alone. Record each tolerance.
  An analytic expected exchange share uses displayed rounding only.
- Record every check with a source file and line. Flag text slips
  separately from the original power decision. Neither agreement
  between transcriptions nor a reproduced result establishes a reading.
