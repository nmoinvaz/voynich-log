# T855 plan: independent recount of T848

Written before any count. Inputs read so far: `results/t848/plan.md`, `README.md`, `scores.csv` (targets). `scripts/t848_brevity.py` is not read until the recount is finished.

## Hypothesis

T848's four rho values (-.228, -.245, -.235, -.239) and its type counts follow from its stated rule when recomputed from the plan text alone, without its code.

Strongest alternative: the numbers depend on a choice the plan leaves open (tokenization of ligature braces, `<->`, uncertain marks, how pages without `$L=A/B` are handled) and my reading of the plan gives different counts.

## Reading of the plan (fixed here)

* Files: `dl/ivtff/ZL3b-n.txt` and `dl/ivtff/IT2a-n.txt`.
* Page language: `$L=` in the page header `<fNN>  <! ... >`. Cells A and B. Other values (C, H, none) are dropped.
* Lines: loci `<page.line,tag>` whose locus type starts with `P` (the tag's letters after any one of `@+*=~&`), i.e. paragraph text.
* Word cleaning (primary reading, P):
  1. resolve `[a:b]` to `a` (first branch);
  2. delete `<...>` markup (including `<%>`, `<$>`, `<!...>`); `<->` counts as a word break;
  3. split on `.` and `,`;
  4. keep a word only if it fully matches `[a-z]+`.
  Braces `{..}` are removed with the contents kept (ligatures), before step 4. Words with `?`, `@NNN;` or `'` are dropped.
* V0 is the unmodified transliteration reading, no normalization.
* Length: number of glyphs, `ch` and `sh` count as one glyph; every other letter is one glyph. Tie rule for the digraph scan: left to right.
* Type: a distinct word string. Cell types: tokens >= 3.
* tokens in the results table: tokens of the cell (all words kept, before the type cut). Also report the token count inside types >= 3.
* rho: Pearson correlation of mid-ranks of (type count, length). Mid-rank = average rank over ties.

Because steps 2 and the brace rule are choices, variants are run as a sensitivity table and labelled exploratory: S1 braces dropped with contents (word then fails or shrinks), S2 `<->` joined instead of split, S3 `,` not a separator.

## Checks

| id | check | pass when |
|---|---|---|
| C1 | tokens per cell | equal to scores.csv |
| C2 | types (>= 3 tokens) per cell | equal to scores.csv, exactly |
| C3 | rho per cell | equal to scores.csv at 3 decimals (scores.csv has 4) |
| C4 | rho cross-check (numpy and scipy are not installed): a second implementation that ranks by pairwise comparison and sums exactly with `Fraction` | equal to the float rho within 1e-9 |
| C5 | p_neg by 10,000 permutations of length among types (own seed) | <= .0005 and the call (rho <= -.15 and p_neg <= .05) is supported |
| C6 | script reading: set iteration, tokenization, A/B split | the script's rule equals my reading, or each difference is listed with file:line and whether it changes counts |
| C7 | script reading: no Voynich value enters gates or controls | gates and controls use only length-permuted types and Bible text; real rho and real (count, length) pairing never enter. The cell's count vector and length multiset enter gates by design; reported separately |
| C8 | a line-by-line difference check of types between my recount and the script's cells | only if C2 fails |

## Decision rule (as given)

* supported: every check C1 to C7 passes.
* refuted: any check fails with a concrete case (file:line, type or number).
* undecided: a check cannot run.

C5 and C8 are extras. C5 failing does not by itself refute the stated rule; it would be reported as a flag.
Bible controls are not rerun. No change to any T848 file.
