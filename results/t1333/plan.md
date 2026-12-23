# T1333 · Independent recount of T737 (#936)

Freeze before counts at base `903e707a8c6d405db68c3c79fcc6f59a62581b48`.
Sources before counting are issue #936, T737 plan, notes, report,
tasks.csv T737 and findings.csv F825. Commit toys before the manuscript
score. Commit the blind pass before reading T737 or dependency code.
Do not run or import those scripts. Gate excluded. Python 3.10 standard
library only, serial at nice 10. Measure transcription order only.

## Blind units

- Read DATA/ivtff/ZL3b-n.txt and IT2a-n.txt separately in file order.
  Use numeric folio, side and panel as page ID. Keep numbered loci with
  marker and type. Exclude the named Rosettes view initially. Count all
  R/C loci before testing readability. Inventory types, markers, pages,
  unreadable units, radius subtypes, chains, pairs and directed type pairs.
- Take primary alternatives. Remove inline tags and braces while keeping
  ligature contents. Split dots, commas and drawing breaks. Use only
  the first token. Require the entire token to match [a-z]+. Do not
  seek a substitute word. Parse initial ckh, cth, cph, cfh, ch and sh
  before single letters. Initially map ch and sh to C and H, compounds
  with gallows to X and keep q o d y s t k p f, other to X.
- Within each page take Cc, Ri and Ro in file order. Skip L/P. Break
  on unreadable ring starts. Keep singleton runs in inventory. For
  adjacent-only break on other loci. For same-type build a chain for
  each exact type skipping other types. For starts-only skip + before
  checking readability. Retain separate lengths for all runs.
- Earlier to later forms one pair per step. Score y>o, y>d, o>q,
  d>q, s>q, q>C and q>H. Count each once. Same-class O/E uses the same
  page margins for each class. Initially print ratios only if E >= 1
  for same-class cells. Record zero denominators explicitly.
- The independent target is ring text. Attempt paragraph opener and
  label comparisons in the blind pass with adjacent readable paragraph
  openings within blocks and consecutive L loci respectively. Prior
  post-stem and opener selection rules are not fully specified by the
  permitted reports. Resolve external reference rows separately after
  committing the blind ring results. Do not use them to tune ring counts.

## Nulls and bootstrap

For each directed class pair sum, across pages with pairs, upper count
times lower count divided by page pair count. Sum those expectations
for the seven classes. Divide the pooled count by this exact expectation.
Exchange lower labels uniformly within page with fixed upper labels.
Check the simulated mean against exact E. For the pooled chain null
shuffle all readable units within a page then restore original chain
lengths. Also shuffle each chain separately. Initially include singletons.
Compute upper p as (1 + draws >= observed) / 10001. Reset Random(737)
per null with 10,000 draws. Use sample SD initially. For the interval,
sample contributing whole pages with replacement 2,000 times. Take
the ratio of pooled O to pooled E, skipping zero-E replicates. Use
interpolated 2.5% and 97.5% percentiles at (n−1)p. Use Random(737)
independently since the original default_rng is outside the standard
library. Retain the original replication sizes for both error estimates.

## Tolerances and decision

- Integer counts, categories and verdicts require exact agreement.
  Deterministic rates, expectations and ratios use the published decimal
  precision (half the final unit for rounding, allowing floating error).
- Every draw-based printed value uses 4 sqrt(SE_original² + SE_own²)
  plus half its last printed digit, without rounding my value first.
  For either upper p use sqrt(p(1−p)/N) per run with its own plus-one
  p, using the most precise available original p and a floor 1/(N+1)
  for either tail. Mean SE is draw SD / sqrt(N). For SD use the
  fourth central moment delta estimate sqrt((m4−v²)/(4Nv)) where v
  is draw variance. Estimate either interval bound's SE by 2,000
  empirical bootstrap resamples of my page-ratio draws using the same
  percentile, Random(1333), drawing the two adjacent uniform order
  statistics via gamma spacings. Where T737 supplies no draws or
  moments use the independent empirical distribution as a plug-in for
  both runs at their respective N. Store both components and tolerance
  per row. Use original SD when printed for a null mean.
- Deciding rows are both readings' ring inventories, primary unit and
  page counts, observed seven-pair totals and their components, exact
  E, O/E, interval endpoints, exchange and pooled primary chain results,
  same-class ring counts, expectations and ratios, ZL's four-page
  concentration and q-opening count, and the joint interpretation of
  the two ZL primary p values. Include corresponding repetitions.
  The gate is taken as reported. Both ZL p >= .05 means refuted,
  both below .05 favors, otherwise mixed. IT is a reproduction check
  and does not decide the original hypothesis.
- Check variants, strict chain null and comparison rows as diagnostics.
  No gate, power or later-study checks. Report one value per row with
  source file and line. Supported if all deciding values match under
  the reviewed convention and T737's refuted call follows. Refuted
  for a deciding mismatch with a concrete case, undecided for a required
  check that cannot run. Retain blind files and quantify unstated steps
  in unstated.csv. Run twice and compare bytes. Exercise --verify and
  require --mutate to fail with exit 1.
