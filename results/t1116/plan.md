# T1116 plan: recount of T834's failed gate (issue #719)

Frozen before any check. Solver: not used. Python 3.10.0 standard library, one process, below-normal priority.

## Read so far
README.md and plan.md of T834, issue #437 with its comments, issue #719. Not read: T834's scripts, logs or CSVs.
The #437 review comment already says the plant counts move with Python's hash seed (set iteration over strata).

## Order
1. Push this plan.
2. Push a blind pass (counts and draws) under the defaults below.
3. Read T834's scripts, logs and CSVs. Adopt its convention for every unstated step, list each in unstated.csv
   with its effect, and judge under that reading. Adopted steps are fitted, not independent.

## Blind defaults
- Data: dl/ivtff/ZL3b-n.txt and IT2a-n.txt. P locus: locus type starts with P. A paragraph starts at marker
  `@` or `*`, or at the page's first P line; every other P line joins it.
- Text: `[a:b]` takes a; `<...>` tags and comments become a space; words are every `[a-z]+` run.
- Glyph length: `ch`, `sh` one each, every other letter one. y = total glyphs / words.
- Keep paragraphs with 10+ words. Stratum = ($I, $L), a missing value is its own value. Drop strata under 8.
- rho: mid-ranks inside stratum, centered, pooled Pearson. Doubled ranks, so every sum is an integer.
- Call: rho <= -.15 tested as S_xy < 0 and 400 S_xy^2 >= 9 S_xx S_yy; p <= .05 as 20 (1 + hits) <= 10001.
- Rank fraction: (mid-rank - 0.5) / stratum size. Plant probability min(1, c * fraction).
  Short: each word of 2+ glyphs loses one. Long: each word gains one.
- c: bisection until the mean realized rho over 400 calibration copies is -.20 or +.20.
- Seeds: random.Random(f'1116:{reading}:{step}'). Strata iterate in sorted order.
- Null sd: exact permutation value sqrt(sum_s Sxx_s Syy_s / (n_s - 1) / (Sxx Syy)), and 100,000 draws.

## Comparison (fixed)
- Published counts: T834's reader log (n = 236 and H|A = 99 in the README). Exact match, stratum by stratum.
- False calls and detections (gates.csv, 6 rows): |mine - published| <= 3 sqrt(p (1 - p) 1000), p = published / 1000.
- Null sd (.0895 ZL3b, .0890 IT2a): within 3 published / sqrt(2 N) + .00005, N = T834's null draws (10,000 if unstated).
- Bars: scramble <= 70, detection >= 800. "Both bars fail" = each of the five published failing rows fails again.
- Swap: x -> -x flips S_xy exactly.

## Verdict
supported: counts exact, null sd, false calls and detections match, both bars fail.
refuted: one of these fails under the adopted reading, with a concrete case. undecided: a check cannot run.

## Controls
- Comparison control: a shifted published value and a shifted parse (min words 11) must be reported as mismatches.
- Two runs byte-identical.
- No manuscript rho is computed: every rho uses x permuted within stratum. No decoding.
