# T1338 plan: recount of T327 (written before any count)

Sources read: issue #941, results/t327.md, the tasks.csv row of T327, finding F325, and the
tasks.csv row of T325 (T327's row says "As T325").
No t327 or t325 script, log or .jsonl file is opened until the first pass is pushed.

## Parse (ZL3b-n.txt)

1. Language is the page header's `$L` (A or B). Pages without it are left out.
2. Keep paragraph loci only (locus type letter P).
3. A paragraph starts at `<%>` or a new page and ends at `<$>`.
4. Delete `<!...>` comments. `<->` and `<~>` are word breaks. Delete other `<...>` tags.
5. `[a:b]` reads as `a`. Delete `{` `}`.
6. Words split at `.` and `,`. A word with any character outside a-z is dropped from its line.
7. Glyphs: cth, ckh, cph, cfh, ch, sh, else one letter.
8. Features: F first glyph, L last glyph, len glyph count capped at 7, word the whole word,
   nw words in the line.

## Pairs and nulls

- word i -> word i+1, i+2, i+3 within a line. Partner class: last, else first, else second,
  else middle. The partner is permuted among pairs with the same (line, partner class).
- Line pairs are consecutive lines of one paragraph (two apart for "two lines down").
  The partner line is permuted among pairs with the same (paragraph, partner is last line).
  Same-rank pairs add the rank and "partner is last word of its line".
- No self pairs: a group's permutation is redrawn until no item is paired with itself
  (up to 100 tries, then left as observed).
- 200 shuffles, fixed seed. z = (observed - null mean) / null sd (n-1).
- MI z: the mutual information of the pair table against its 200 shuffled values.
- Same O/E: pairs with equal features / null mean of that count.
- Cell: E = null mean >= 5, |z| >= 4, observed outside all 200 null values.
- Subsampled reference: 10 draws of in-line L->F pairs, without replacement, as many as the
  line-break pairs; each draw's MI z uses the same pair positions in the 200 full shuffles.
  The range is the minimum and maximum of the 10 z values.

## Tolerances

- Exact counts (observed cell counts, odd-cell totals) match exactly.
- Draw-based values: |T327 - recount| <= 4 * sqrt(SE_target^2 + SE_own^2) + half the last
  printed digit. T327 reports no SE; with 200 draws on both sides SE_target = SE_own = SE.
  - null mean E: SE = sd / sqrt(200)
  - z and MI z: SE = sqrt((1 + z^2 / 2) / 200)
  - O/E: SE = (O/E) * sd / (E * sqrt(200))
  - subsample range ends: SE = sd of the 10 subsample z values

## Deciding rows

- Junction word i -> i+1, L->F, A and B: MI z, same O/E, same z.
- Line end -> next line start, L->F, A and B: MI z.
- Subsampled reference, A and B: minimum and maximum.
- Line start -> next line start, F->F, A and B: MI z and same O/E.
- Named cells, each odd in the named direction in the language(s) where T327 lists it, with
  observed count exact and E and z within tolerance. Junction favored y->q, r->a, s->a, o->l,
  o->r, l->k, n->ch, n->o; avoided y->a, n->q, r->q, l->q, n->k, n->l, n->r. Line openings
  o->q, y->o, q->ch, q->sh, d->q.

All other Voynich numbers in the report and F325 are compared but do not decide.
Latin, planted and negative controls are out of scope.

## Decision

Supported if every deciding value matches and the calls follow (junction MI z >= 4; line-break
MI z < 4 and below the subsample minimum; line-opening same O/E < 1). Refuted if one fails under
the reviewed code's convention, with the failing case. Undecided if a check cannot run.
Where a step above is unstated in T327, the reviewed code's convention is applied after the
first pass is pushed, and listed in unstated.csv.
