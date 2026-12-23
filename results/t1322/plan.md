# T1322 · Independent recount of T638 (#925)

Base `b43fa462b6da23a1fb95ee7345a91e2120678f1f`. Before counting, use
only T638's plan, README, marks, facts, tasks.csv row and finding F717.
Push this plan and commit runnable toy checks before any score. Do not
open the reviewed code until the blind pass is committed. Never import
or run that code. Python 3.10 standard library, one process, nice 10.
Record input hashes. I have used T442's shared IVTFF reader previously.
Write a fresh reader here.

## Parsing and adjacency

- Read DATA/ivtff/ZL3b-n.txt and IT2a-n.txt separately in file order.
  One P locus is a line. Use numeric folio plus side and panel as page,
  keeping pages without A or B. Omit the named rosettes view. Preserve
  numeric line and source line. Keep non-P context for adjacency.
- Only literal `<%>` marks a line. Choose the first alternative, remove
  comments and tags, retain ligature contents and both sides of drawing
  gaps. Tokenize within words. Count ch, sh, ckh, cth, cph and cfh as
  one each. Count each ? and numeric rare code once. Initially count
  c around a numeric code ending in h as a single bench. Gallows openings
  are k, t, p, f, the four compound benches or a rare gallows bench.
  Exclude a bare rare or unreadable opening from the scored lower lines
  only. Keep its length for the page and its use as an upper line.
- Form consecutive P pairs on one page. The page top and a new block
  (@) have no upper line. An = title cannot be the lower line but may
  be upper next. Accept = or * after a marginal letter as a new line,
  looking back to the preceding P. Reject + after a label. Initially
  use + after P as ordinary adjacency. Record ambiguous cases. Do not
  use line-number differences as physical distance.
- For each page remove from the median only upper lines of valid pairs
  with a marked lower line, including unreadable marked starts. Retain
  page ends. Use ordinary median (average the middle two when even).
  Require at least three reference lines. Short is strictly below 0.8
  times that median. Equality is full. Retain a per-line ledger.

## Statistics

Pool eligible marked starts. D is gallows/full minus gallows/short,
each divided by the number of marked starts of that kind. A missing
denominator leaves the result undefined. For each reading reset
Random(638) and permute the opening labels among eligible marked
starts within each page 5,000 times. Keep the short assignments fixed.
Use the inclusive upper tail and (hits + 1) / 5,001. Check it against
the exact convolution of page hypergeometric probabilities. Independently
reset Random(638) and resample the same number of contributing pages
with replacement by choices in encounter order, pooling their counts
each time. Use 5,000 draws and linearly interpolated percentiles at
(n−1) times .025 and .975. Record undefined draws separately.

Leaning requires D >= .10 and p < .01 in both readings. Not leaning
requires the upper interval end < .10 in both. Otherwise undecided.
Commit the blind pass before resolving any omitted choices from code.
Record reviewed conventions and their effects separately in unstated.csv.
Compare two independent runs byte for byte. Exercise --verify and require
--mutate to exit 1 on a deliberately wrong toy result.

## Decisions and tolerances

- Deciding rows are the fixed ZL and IT entries in marks.md lines 7–8,
  including counts, shares, D, bounds, p, mean permuted D and calls,
  their repetitions in README.md lines 9–10 and F717, and the joint
  call. Supported if all match and the original undecided call follows,
  refuted on any decisive discrepancy under the reviewed convention
  with a concrete case, undecided if a required check cannot run.
- Diagnostic rows are facts.md, the planned sensitivities and mark
  comparisons in marks.md lines 16–52 and related descriptive counts.
  Use the same rule with the indicated section, cutoff, page-last or
  drawing exclusion. Transfer marks by page and numeric locus to ZL
  for IT, GC and FG. Score ZL openings by agreement on marking with IT.
  No simulated editors, T611/T635 recomputations or post hoc rows.
  In particular the centered-line removal in F717 is post hoc.
- Integers and calls must match exactly. Round deterministic shares
  and D to nearest at the printed precision. For each p in each row
  use 3 sqrt(p(1−p)/5000) with my plus-one p. For each permuted mean
  use three sample standard deviations of the permuted D values over
  sqrt(5000). For each lower and upper bound separately use three times
  the sample standard deviation of that percentile in 5,000 resamples
  of my own bootstrap distribution. Simulate the adjacent uniform order
  statistics by their Dirichlet spacings and index into the sorted
  empirical draws. Use Random(1322) per row. Compare draw-based values
  at the precision printed for each occurrence, with these row-specific
  tolerances. Include source file and line in checks.csv.
