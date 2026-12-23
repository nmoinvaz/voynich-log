# T1234: independent recount of T624 (plan, fixed before any count)

Issue #837. Solver commit at start: 73d38a1c (not built or used, stdlib only). Python 3.10.0,
one process, below-normal priority. Data: `voynich-log/dl/ivtff/{ZL3b-n,IT2a-n}.txt`.

## Read before this plan

Issue #837, `results/t624/{README.md,plan.md,t624.md}`, F697 and F1170 in findings.csv, the
closing comment of #693 (T1090 replay), and the bodies of #30 (T386) and #35. No script of T624 or
T386 and no T386 result file. The published counts were seen, so the recount is not blind to them.

## Blind-pass conventions (mine, where T624's plan is silent)

- Pages with `$I=H` and `$L=A` or `$L=B`. Loci of type P only.
- `<!..>` comments removed. `<->` and `<~>` split words. Other `<..>` tags removed.
- `[x:y]` reads x. Braces are removed and their letters kept. `.`, `,` and spaces split words.
- A word holding anything outside a-z is dropped.
- A glyph is `cth|ckh|cph|cfh|ch|sh` or one letter.
- Core = the word without its first and last glyph, at least 2 glyphs, A+B count at least 3.
- Pairs: unordered pairs of distinct cores at glyph edit distance exactly 1.
- Tie: equal counts in A or in B. Reversal: (a1-a2)(b1-b2) < 0, raw counts.
- Null: (a,b) count pairs shuffled within (glyph length, floor(log2(a+b))) groups,
  4,999 draws, `random.Random(624)`.

The blind pass also records each switch alone: glyph = letter, comma joins, non-a-z words kept.

## After the blind pass

Commit and push the blind counts, then read `scripts/t624_variants.py` and its loader. Where T624's
plan leaves a step unstated, take the reviewed convention, list it in an unstated-steps table with
its effect, and judge the numbers under it. A step where the reviewed code departs from T624's
plan text is not "unstated"; it is judged under the plan text and reported.

## Checks and tolerances

Published values are those of `results/t624/t624.md` (4 decimals), for ZL and IT.

- Exact: cores, pairs, ties, reversals (integers) and share (4 decimals).
- Draw-based: null mean, upper p, lower p. Mine is rounded to 4 decimals, then must lie within
  3 Monte Carlo standard errors of the published value. N = 4,999, from my own draws:
  - null mean: tolerance = 3 s / sqrt(N), s = sample SD of the drawn shares.
  - p: p = (k+1)/(N+1); tolerance = 3 sqrt(p (1-p) / N). A p of 1 has tolerance 0.
  - No percentile is published.
- Also reported, not judged: the exact null mean (rational), and the spread over 10 other seeds.
- T624's decision rule: lower p <= .01 in both readings means a deficit.

## Controls

- A hand fixture (insertion, substitution, tie, two-edit exclusion, short word) must give its known
  counts before the manuscript is read.
- The comparison must fail a published count changed by 1 and a null mean moved by 4 tolerances.

The planted-power run (20/20) is outside the rule's list and is not rebuilt.

## Verdict

supported if every exact value matches and every draw-based value is within tolerance; refuted if
one fails under the judged reading, with a concrete case; undecided if a check cannot run.
