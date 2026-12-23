# T1312 plan: independent recount of T322

Written before any count. Sources read: issue #915, T322's row in tasks.csv,
results/t322_ZL3b-n.md, results/t322_IT2a-n.md, finding F355.

## Data
~/Source/voynich-log/dl/ivtff/ZL3b-n.txt (primary) and IT2a-n.txt (replication). The reports name
copies under voynich_20261028/data/, which are not in this checkout; SHA-256 is recorded in the output.

## Parse
1. Locus lines are `<page.n,XTT>`: page is the name before the dot, TT the two-character locus type.
   Keep only types starting with P. Other loci are skipped and do not break a paragraph.
2. A paragraph opens at `<%>` and closes at `<$>`, on one page. Consecutive P lines inside it form a
   pair (upper, lower).
3. Opening glyph: drop `<...>` markup, replace `[a:b]` by the first reading, drop braces, strip
   leading `.`, `,` and spaces. The first unit is one of cth, ckh, cph, cfh, ch, sh, an `@nnn;` code,
   or one character. A line opening with `?` has no opening; pairs using it are dropped.
4. Stacked: both lines P0. Displaced: lower line P1. All: every pair.
5. Observed: upper and lower openings are equal.
6. Expected: group all pairs by (page, class), class = locus type of the lower line. For pair i,
   E_i is the share of pairs j in its group, excluding any j whose lower line is pair i's upper line,
   whose lower opening equals i's upper opening. A group row with no eligible j contributes 0.
7. O/E = sum observed / sum E_i over the set.
8. Subsets: 5000 subsets of stacked pairs, size = displaced n, without replacement
   (random.Random(1312)). Percentile p is sorted[int(p/100*5000)].

## Tolerances
- Counts (n, observed): exact.
- Expected: exact at one decimal. O/E: exact at two decimals. These are not draw-based.
- Subset percentiles: |T322 - recount| <= 3*SE + 0.005. SE is the standard deviation of that
  percentile over 2000 bootstrap resamples of my 5000 draws; 0.005 covers the two-decimal print.
  An SE is computed separately for each percentile and each file.

## Deciding rows
Both files: stacked and displaced n, observed, expected, O/E; the three subset percentiles; T322's
verdict word. Non-deciding: the all-pairs row, F355's notes (65 displaced; T866's 227).

## Decision rule
supported: every deciding value matches. refuted: one deciding value fails under the reading the
reviewed code uses for unstated steps, shown with a concrete case. undecided: a check cannot run.

T322's own rule, applied to my values: supported if displaced O/E >= stacked 95th percentile,
refuted if <= the median, else undecided.
