# T1345 · Independent recount of T690

Base `780ec1219c9b2fcea7b8015ca25c2eb4a6a61c5c`. Before counting use only
issue #948, T690 plan and report, tasks.csv:691 and findings.csv:800.
Push this plan first. Commit toy checks before any manuscript score.
Commit blind results before inspecting any original implementation or
score file. Rebuild in Python standard library without importing or
running T690 or its dependencies. Use nice 10 and one process at a time.

## Blind pass

- Input DATA/ivtff/{ZL3b,IT2a}-n.txt. Keep full panel IDs. Use ZL page
  $H for both readings per tasks.csv and record disagreements with IT.
  Require the reading's $L. Use hand 1 with A, hand 2 with B and hand
  3 with B. Exclude unassigned pages including f115r, hand 3 A pages
  (separate A-1 comparison), missing languages and all other hands.
- In file order keep paragraph P loci. Split paragraphs on a new
  page, @, <%> or preceding <$>. Keep the first alternative, strip
  tags and ligature braces, split at dot, comma and drawing breaks.
  Keep only all-lowercase ASCII words, drop empty lines. Treat ch, sh,
  ckh, cth, cph, cfh as single glyphs before taking single letters.
  Report pages, paragraphs, lines, words and adjacent pairs per cell.
- Each line of n retained words gives n−1 consecutive pairs. Do not
  cross lines. Pool the previous last and next first glyph table within
  each cell. Compute empirical mutual information in bits and count
  equal glyphs. Initially permute entire words within each line keeping
  first and last slots fixed and shuffling the middle. Use fresh copies
  and Random(20) for A or Random(1020) for B, 200 draws. Standardize
  by the null mean and population SD. Same-glyph O/E divides observed
  by mean simulated equal count. Positive requires MI z >= 4 and same
  z <= -4. Retain the observed values and null draws.
- Save the three adjacent boundary tables (end-start, end-end and
  start-start). The permitted texts give no definition of item 7's
  coverage table, ratio numerator or denominator, draw count or natural
  ranges. Mark coverage, all three R values, component calls and
  overall classification unresolved in the blind pass. Recover those
  steps after commit under the reviewed convention, using Random(367).
  Do not infer a formula by fitting the printed results.

## Review and tolerances

List differences and their effects in unstated.csv. Use the reviewed
conventions and original sample sizes for judgment. Report a check per
printed value, including repeats, source and both SE components.

- Integers and categories require exact agreement. Deterministic rounded
  values allow half the last printed unit, including percentages in
  percentage points. Allow only floating roundoff beyond this.
- For each estimate based on draws add 4 hypot(SE_T690, SE_recount)
  to the rounding allowance. For each run use its own draw count N.
  For a null mean use SD/sqrt(N). For O/E use abs(O/E) times the
  mean's SE divided by abs(E). For z use the SD of the influence
  values −u − z (u²−1)/2 divided by sqrt(N), where u is the centered
  null draw in SD units. This includes covariance of the mean and SD.
  Use original draw summaries or draws if archived. For missing moments
  use the independent draws as a plug-in at the original N and with
  the original published estimate, at full precision when available.
- For a simulated R or coverage use the same first-order propagation
  through its reviewed formula, retaining shared draw covariance.
  For a nonlinear draw procedure without accessible component draws
  use the sample SD across 20 full reruns at consecutive seeds from
  367 as a plug-in for a single run on either side. For deterministic
  quantities SE is zero. Report unresolved zero denominators explicitly.

## Decision

For all six cells, deciding rows are paragraphs, lines, words and
junction counts, MI z, same-glyph O/E and z, item 2 threshold calls and
item 7 end-start R, including matching occurrences in F799. Check the
remaining two R values, coverage, item 7 calls and descriptive prose
as diagnostics. Flag misleading prose separately. Exclude gates, plants,
pooled reproduction, hand 5, A-1 and size-matched exploratory page draws.
Supported if all deciding values match under review, refuted for any
deciding failure with a concrete case, undecided if a required check
cannot run. T690's shared-hand inference stays outside this recount.
Require --verify to pass, --mutate to exit 1 and two runs to match
byte for byte.
