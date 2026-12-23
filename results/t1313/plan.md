# T1313 plan: recount of T527 (labels round a ring by position)

Written before any count. Read so far: the issue, F609, results/t527/plan.md, results.md and
controls.md. No t527 or T517 script, log or other output opened. Data: `dl/ivtff/ZL3b-n.txt`.
Own parser, Python standard library only (python3.14 -I -B), one process at nice -n 10.

## Parse

1. Page = `<fNN>` header. Locus = `<page.n,XTT>` line: X is the position code (`@ & + = * ~ /`),
   TT the two-character type. Comment lines (`#`) are skipped.
2. Clock = `<!hh:mm>` at the start of the locus text.
3. Ring = a maximal run of consecutive loci on one page with the same type TT, TT starting with L
   or R, every locus clocked; kept if it has 4 or more loci. The position code does not break a run.
4. Position = 1-based index in file order within the ring.
5. Text = the locus text after the clock. `[a:b...]` takes the first option, `{..}` keeps its
   content, `<->` splits words, other `<...>` tags are dropped, `.` and `,` split words.
6. A label with any character left outside a-z is unreadable: position kept, left out of tests.
7. Glyphs: `cth ckh cph cfh ch sh` single, else one letter. Length sums over words.

## Statistics

- Length: per ring, Spearman rho (midranks) of length against position over readable labels;
  pooled = mean weighted by readable count. A ring with constant length or position counts rho 0.
- Null: lengths shuffled within ring, 200000 draws, `random.Random(1313)`. p = (hits+1)/(N+1),
  hits = draws with |stat| >= |observed| - 1e-12.
- Fifth: min(4, 5*(position-1) // (n-1)), n = all loci in the ring; mean over readable labels.
- Opening: indicator = first glyph is k t p f cth ckh cph cfh, or is a commonest first glyph of
  the ring's readable labels (all ties). Rings whose first locus is unreadable are skipped. Exact
  Poisson-binomial with Bernoulli(k/n); p = sum of P(x) <= P(observed)*(1+1e-9).
- Word count, zodiac-only and other-only rho: same length test (zodiac = type Lz), 200000 draws.
  Gallows-only and commonest-only openings: same exact test.
- Controls: 400 synthetic ZL-format files each, read back by the same parser; all labels of a ring
  permuted over its positions; 4000 draws per file. C1 trims the last glyph with probability
  s = (position-1)/(n-1), keeping at least 1 glyph; unreadable labels are not trimmed. C2 uses the
  same files untrimmed. C3 replaces the first glyph of the first label with `x` if that label is
  readable. Seeds: 13131 + file number.

## Tolerances (fixed now)

- Counts, table entries and words: exact. A rounded exact value matches if my value rounds to the
  printed digits.
- Draw-based values: |T527 - mine| <= 3 MC standard errors from my draws plus half a unit of the
  last printed digit (rounding). SE of p and of a control share: sqrt(q(1-q)/N), q my value, N the
  draws (200000) or files (400). SE of the null sd: sd/sqrt(2N). SE of the null mean: sd/sqrt(N).

## Deciding rows

Ring count 32 (28 zodiac, 4 other), labels 363, unreadable 8; pooled rho, null sd, length p, length
p below .005; the five fifth means; first-label openings 28 of 32, expected 24.62, opening p;
controls C1, C2 and C3 pass or fail; T527's verdict word (undecided) under its plan's rule.
Everything else (per-page and per-ring tables, null mean, control shares, fifth counts, first-label
and overall means, exploratory rows) is compared and reported but does not decide.

## Decision rule (issue #916)

supported if every deciding value matches; refuted if one fails under the reviewed code's
convention, with a concrete case; undecided if a check cannot run. A step the plan leaves unstated
takes the reviewed code's convention, read only after the blind pass is pushed, and is listed in
unstated.csv.
