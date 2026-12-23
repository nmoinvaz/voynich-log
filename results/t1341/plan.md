# T1341 · Recount of T644 (#944)

Written before any count. Judged by the rule in #944.

## What I had read

- results/t644/plan.md, README.md, tables.md, T644's tasks.csv row, F727.
- Also, outside that list: T643's tasks.csv row and the findings.csv row F725. #944 names F725 as
  T643's finding, but that row is T002's.
- Memory notes from earlier recounts on this machine (T586, T375, T635). They describe how some
  shared line readers parse IVTFF. I do not use them in the first pass. I do not remember T644's code.
- No scripts/t644*, scripts/t643*, T586 script or T644 log is opened before the first-pass counts
  are pushed.

## Parse (first pass, my choices from the format)

1. ZL3b-n and IT2a-n from ~/Source/voynich-log/dl/ivtff. Skip `#` lines.
2. Keep pages whose header has `$L=A` or `$L=B`. Take quire from `$Q`. All page names count.
3. Keep loci whose type starts with `P`.
4. A paragraph starts at a line with `<%>` and ends at a line with `<$>` or at the end of the page.
   P lines outside a paragraph open one.
5. Clean a line: drop `<!...>`, `<%>`, `<$>`. `<->` and `<~>` split words. `[a:b]` takes `a`.
   Drop `{`, `}` and `'`. `@nnn;` becomes `*`. Split on `.`, `,` and spaces.
6. A line's class is the start of its first word: `q`, `ch`, or other. For the descriptive pairs:
   `o` and `q`, `d` and `q`. A line with no word is other.

## Counts

- Pairs: lines i and i+k of one paragraph, k = 1, 2, 3, all lines. F = upper q, lower ch. R = the
  reverse. D = F - R. Rate = D / all pairs at that distance.
- Fixed lines: first, second, last. The rest are middle lines.
- Orientation p: per paragraph, over distinct arrangements of its middle labels, keep those with the
  observed F + R and take the distribution of F. Convolve over paragraphs. p = P(sum F >= observed).
  Computed exactly by dynamic programming, checked against brute force on synthetic paragraphs.
- Block p: per paragraph and draw, a first block of 0, 1 or 2 middle lines (uniform), then blocks of
  3, the last clipped. Shuffle within blocks. 5,000 draws, Random(644) per reading and pair.
  p = (1 + draws with D >= observed) / 5001. The same index permutations serve data, controls and
  omissions. Beside it I compute the exact block probability.
- Distance p (beside): D at k = 2, 3 under unrestricted middle shuffles, 5,000 draws.
- Leave-one-out: drop each page and each quire; largest orientation and block p.

## Controls (separate Random(644) per reading)

- Ordered: 20 draws of uniform middle shuffles conditioned on total F = observed F, sampled exactly.
- Drift: shuffle middle lines, give each a uniform key, subtract s from q keys, add s to ch keys,
  sort. s = 0, .1, ..., 1. 500 key sets reused across s. Pick s whose mean D is closest to the
  observed D, ties to the larger s. Then 20 fresh drift texts at that s.
- A text is called "immediate neighbor" if orientation p < .01, block p < .01, and rate at k = 1 is
  strictly above the rates at k = 2 and 3.

## Tolerances

- Exact counts (D, F, pair totals, pages, quires): equal.
- Orientation p is exact: within half the last printed digit (2.0e-6 +- .05e-6, 1.3e-6 +- .05e-6).
- Block p and hit count (0 of 5,000): 4 sqrt(SE_target^2 + SE_own^2) + half the last digit, with
  SE from q = (hits + 1) / 5001 and both runs at 5,000 draws, so SE_target = SE_own. For the count,
  SE = sqrt(5000 q (1 - q)) and the half digit is .5.
- Drift maximum mean D (14.1, 12.8): SE = sd of D over my 500 draws / sqrt(500), SE_target = SE_own,
  half digit .05.
- Control counts (20/20, 0/20): SE = sqrt(20 q (1 - q)), q = (k + 1) / 22, plus .5. The gate bars
  (ordered >= 18, drift <= 1) must also hold.
- Claims "under .001" and "peak at one line apart": true or false.

## What decides

Every number and claim in F727, for both readings: D at k = 1, 2, 3; orientation p; block p; the
0 of 5,000; every page and quire omission under .001 for both tests; o-q and d-q rates highest at
k = 1; ordered 20/20; drift maximum mean D; drift called 0/20. Then the call: immediate neighbor in
both readings with both gates passed.

The other numbers in tables.md and README.md are compared and reported beside. "rerun here: tables
identical, the separate audit agrees" is not a number and is not checked.

- supported: every deciding value matches and the call follows.
- refuted: one fails under the reviewed code's convention, with the concrete case.
- undecided: a deciding check cannot run.
