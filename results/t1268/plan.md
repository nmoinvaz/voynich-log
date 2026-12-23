# T1268 plan: recount of T558 (issue #871)

Written before any count.

## What I read first

T558's `plan.md`, `t558.md`, `controls.md`, finding F631, and the v4j source in `dl/t463_v4j`
(`SlotAlphabet.java`, note 005), which T558's plan names as the classifier's rules. A `findings.csv`
search for the slot grammar also showed the rows F582, F590, F596, F608, F613 and F621 (F621 is T540's
finding). No script and no other result file of T558 or T540 was opened.

## Steps of the first pass (`scripts/t1268_count.py`), each a reading of my own where unstated

1. Loci of type P only. Section from the page header `$L=A` or `$L=B`.
2. `<!...>` comments dropped, `<->` and `<~>` are spaces, other `<...>` dropped. `[a:b]` takes `a`,
   braces dropped, `@nnn;` becomes `?`. Lower case. Split on `.` and `,`.
3. v4j `fromEva` replacements; a token with anything left unmapped is unreadable (as v4j drops it).
4. Regular: v4j greedy 12-slot parse consumes the whole token; then v4j's push-right moves.
5. Per section, over readable tokens: one-off = type seen once; common = type seen at least twice
   (regular or not).
6. A regular one-off splits if a glyph boundary (slot-alphabet glyphs) leaves two common words. Each such
   word has weight 1, shared equally among its valid cuts.
7. Boundary `a|b`: slots 1 to 12 of the glyphs on each side, in the parse of the whole word.
8. Null: 10,000 draws; each split word gets one uniform cut among all its glyph boundaries. p_max and
   p_t are (draws >= observed + 1) / 10,001. Median and 99th percentile of the draw maximum. Expected
   share is computed exactly.
9. Random joins: every ordered pair of common types whose glyph strings joined parse as one regular word
   that is not a type of the section; each pair counts once. Exact.
10. Comma-joined ZL3b: delete `,` in the text before step 2.
11. Planted controls (T558's 4A, 4B, 5A, 5B) depend on a procedure the three files do not state. They
    wait for the second pass and decide nothing.

## Tolerances

- Exact values (word counts, shared counts, shares, weighted splits, regular percentages, exact random
  joins): mine rounded to T558's printed precision equals T558's value.
- Draw-based values: |T558 - mine| <= 3 SE + half a unit of T558's last printed digit. SE of a p value is
  sqrt(p(1-p)/10000) from my p. SE of a null percentile is the standard deviation of that percentile
  over 200 bootstrap resamples of my draws.
- The "within 1 point" claim in F631: each of my four regular shares, IT2a minus ZL3b, at most 1.0 in size.

## Deciding rows

Those behind the issue's hypothesis and F631: IT2a A and B and ZL3b B top boundary and share, their
p_max, ZL3b A p_max, split counts (IT2a B 388, ZL3b B 475, 288 shared), IT2a B null median and 99th
percentile, random joins at 3|5 (IT2a B 22.1%, ZL3b B 18.5%), and the within-1-point claim. Also the
premise table and T529 rows on IT2a and the IT2a boundary tables' shares and weighted splits. Null
expected shares, per-boundary p_t (except 3|5 in IT2a B), the comma-joined variant, the ZL-only table rows
and the planted controls are reported and do not decide.

## Verdict rule (from the issue)

supported if every deciding exact value matches and every deciding draw-based value is within tolerance;
refuted if one fails under the reviewed code's convention, with a concrete case; undecided if a check
cannot run.
