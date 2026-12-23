# T1391 plan: independent recount of T180 (halves of a word)

Written before any count. Source for the rule: T180 section and task row of results/t177_183.md, and F182, only.
Reviewed scripts (t177_183.py and imports) are not read or run before results/t1391/counts_primary.txt is written.

## Hypothesis
T180's Voynich and Latin values follow from its stated rule: tokens of 4 or more glyph units, split at the middle,
MI between halves less MI with halves shuffled, over the smaller half-entropy. Logged: A 7,072 tokens .189;
B 17,359 tokens .259; Latin 28,750 tokens .346; bar .173 (half of Latin). Italian, Timm, Naibbe are out of scope.

## What favors / refutes
- Favors: my counts give the same token counts and ratios within tolerance under one declared reading of the unstated steps, and the call follows (A and B above half of Latin, so not combinatorial).
- Refutes: a deciding value misses under the primary reading, or under every variant in the grid, with a concrete case (file:line in checks.csv).
- Undecided: the Latin text cannot be identified from the report (then Latin rows and the call are undecided; A and B rows still run).

## Rule (my rebuild)
- Tokens: ZL3b-n.txt text lines of pages with $L=A (114 pages) or $L=B (83 pages). Inline `<...>` removed, except `<->` and `<~>` which split words. `.` splits words.
- Units: cth ckh cph cfh ch sh as one unit each (longest match first), every other character one unit.
- Keep tokens with >= 4 units. Left half = first n//2 units, right half = the rest (primary).
- MI: plug-in MI in bits from joint counts of (left, right) over tokens. Half entropies H_L and H_R plug-in, bits, over tokens.
- Shuffled MI: right halves permuted across tokens, mean over draws. Ratio = (MI - mean shuffled MI) / min(H_L, H_R).
- Draws: 200 permutations, random.Random(1391), primary. Grid cells use 20 draws only when the token counts match.
- Latin: unstated. Candidates, in order: Latin.xml Bible text (letters a-z lowercased, verse text), then Pliny books 20-27. Prefix length chosen by matching 28,750 tokens of >= 4 letters (unit = letter). Selecting by that count is fitted to the logged value and is labeled exploratory.

## Primary reading of unstated steps (fixed now)
| step | primary | variants in grid |
|---|---|---|
| braces {..} | delete the letters inside (loader as logged) | keep letters, drop braces |
| alternates [a:b] | take a | take b |
| comma | word separator | ignore (join) |
| apostrophe | drop | one unit |
| unreadable `?`, `@NNN;` | token dropped if it holds either | keep as unit |
| loci | all text loci | paragraph loci (P*) only |
| odd split | left n//2, right rest | left (n+1)//2; drop middle unit |
| fRos | included (its $L=B) | n/a |
The grid is every combination (2^6 x 3 = 192 cells for tokens, counts only). Cells matching both token counts get ratios.
Any cell chosen only because it matches is exploratory. The committed-loader values (letters in {..} kept) are reported beside the logged-loader ones.

## Tolerances
| value | type | tolerance |
|---|---|---|
| token counts A, B, Latin | exact count | equal |
| MI, entropies | closed form | equal to the last printed digit when T180 prints them (it prints none) |
| ratio A, B, Latin (3 decimals) | draw-based (shuffled MI) | abs diff <= 4*sqrt(SE_t^2+SE_o^2) + .0005; SE_o from the 200 draws; SE_t = SE_o*sqrt(200/target draws), target draws unknown so SE_t = SE_o |
| bar | closed | bar = Latin ratio / 2; printed .173 |
| call | derived | A and B ratio > bar, using my ratios |
No p or share is at 0, 1 or the floor, so no pooled-SE rule is needed.

## Deciding rows
Token counts A, B, Latin; ratios A, B, Latin; the call (A and B above the bar; "A misses the bar by .016").
Not deciding: Italian, Timm, Naibbe, grid cells other than the primary and the ones named in README as exploratory.

## Controls
Shuffle control: a permuted-right-half text must give ratio near 0 (|ratio| < .01). Exact-dependence control: right half = copy of left half must give ratio near 1 for those tokens (>= .5).
Run first; if either fails, no scoring.
