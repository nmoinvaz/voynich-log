# T964 · Does an independent recount reproduce T935's same-word choice?

[Issue 567](https://github.com/nmoinvaz/voynich-log/issues/567), branch runs/i567-t964 from origin/main (bb1c1ad1).
Runner surface-laptop-4, Python 3.10 standard library, one process at below-normal priority, no subagents.
Frozen before any count. Inputs read: the issue body, the rule on #538, results/t935/plan.md, README.md,
verdict.csv and arms.csv (the claimed numbers), and the data files voynich_20261028/data/ZL3b-n.txt and
IT2a-n.txt (byte-identical to dl/ivtff/). Their format was looked at (header variables, locus types, which
characters occur) but no count was made. No T935, T913 or T442 script is opened until the recount is written
and run. `scripts/t913_above.py` ("loader as") is therefore not read; the loader steps below are my reading of
the rule and are listed as unstated steps.

## Rule (issue body and #538)

Rebuild: the P-line words of ZL3b and IT2a, the ch/sh, k/t and a/o choice sites, the later-use pairs within a
page, same-word and other-word agreement at the same remove against each word's section rate, D, the next-page
D' and the page-habit row. D does not depend on the seed; the null sd is checked only for size. supported if
pairs reproduce exactly and every D to 4 decimals, each null sd within 15%; refuted if a decisive number
fails under that reading, with a concrete case; undecided if a check cannot run.

Decisive numbers (T935 README, arms.csv):

| Reading | Pairs | D | null sd | next-page pairs | D' | D' sd | page habit | habit sd |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ZL3b | 12,831 | +.00123 | .00172 | 9,455 | +.00050 | .00100 | +.00574 | .00101 |
| IT2a | 12,678 | +.00205 | .00175 | 9,336 | +.00047 | .00103 | +.00619 | .00102 |

Beside, not decisive (arms.csv; D, pairs): ch/sh +.00173 (2,758) and -.00007 (2,746); k/t +.00280 (3,153) and
+.00500 (3,123); a/o +.00031 (6,920) and +.00154 (6,809); A +.00576 (2,618) and +.00861 (2,584); B +.00007
(10,213) and +.00036 (10,094); neighbor edges both differ -.00242 (6,383) and -.00134 (6,213); either differs
+.00078 (11,774) and +.00155 (11,593). Italian, Latin, the gate and the planted copies are outside this issue
and are not rebuilt. Pass for a D: |mine - stated| < .000005 (the stated 5-decimal figure), and my 4-decimal
value equals the stated 4-decimal value. Null sd: mine within 15% of stated, from 2,000 draws (the sd of an
sd from 2,000 draws is about 1.6%).

## Method

1. Pages. A page header is `<name>` followed by `<! ... $L=. $H=. $I=. ...>`; pages are in file order; `fRos` is
   a page. Keep pages with $L = A or B. Section = the strings ($L, $H, $I).
2. Lines. P lines: locus type letter P (any subtype), no letter suffix. Text cleaning in this order: remove
   `<!...>` comments; remove every tag except `<->` and `<~>`; first alternative of `[a:b]`; drop braces and
   keep their contents. Separators: `.`, `,`, `<->`, `<~>`. Empty tokens are dropped. A line with no words
   still exists but holds no words.
3. Paragraph first line: the line's text holds `<%>`.
4. Units, scanned left to right: `cth|ckh|cph|cfh` (bench gallows, own units, not counted), then `ch|sh`, else
   one character. Features: ch|sh, k|t (single-character units only), a|o (single characters). A use is one
   such unit. The word is masked by replacing that unit with `#`. Value = 1 for ch, k, a; 0 for sh, t, o.
5. Stratum = (feature, masked word, section). Size N and rate p = (sum of values)/N count every use on every
   kept line. Only strata with N >= 10 have uses ("valid"); smaller strata take no number s and are never y.
6. Eligible = valid and not on a paragraph's first line. Per page and feature, eligible uses in reading order
   are numbered s = 1, 2, ... The position of a word is its index among all words of the page's P lines.
7. For a later use i: j is the nearest earlier eligible use in the same stratum whose word is >= 2 positions
   back. k = s_i - s_j. y candidates: earlier eligible uses of the same feature in another stratum, >= 2
   positions back. Keep those minimizing |(s_i - s_y) - k|, equal weight on ties. No j or no y drops i.
8. r = value - p. c(a, b) = r_a r_b - E with E = -p(1-p)/(N-1) in the same stratum, else 0. d = c(i, j) - mean_y
   c(i, y). D = mean d over all pairs, three features pooled. Page habit = mean over pairs of mean_y c(i, y).
9. Next page: the next page in file order, in the same section, that holds any valid use (any feature, any
   line). For each i that has a pair in step 7: j' = eligible uses of the same stratum on that page, y' =
   eligible uses of the same feature in other strata on that page. d' = mean c(i, j') - mean c(i, y'); i with
   no j' or no y' drop. D' = mean d' (each i weighs one). Next-page pairs = the number of i kept.
10. Arithmetic: the observed numbers use fractions, exact; the null uses floats. The observed numbers are also
    computed by a second route (straight loops over the page lists, with a per-page-feature sum for y' only in
    the null) and the two must agree to 1e-12.
11. Null: values shuffled inside each stratum over all valid uses, 2,000 draws, Random(f'964:{label}'). Sd of
    D, D' and the page habit over the draws; one-sided p = (1 + hits)/(1 + draws), beside only.
12. Beside arms: D over the pairs with the feature; with the page's $L; with neighbor edges. Edge of a use =
    (last character of the previous word on the line, first character of the next word on the line), empty at a
    line's end; "both differ" = both parts of i's edge differ from j's, "either" = at least one differs.
13. Fixtures on a synthetic reading: tokenizer cases; the main route against a brute-force reference by
    definition, equal exactly in fractions; a word-memory plant raises D; a mutant that picks j at random
    must change D; threshold checks of the pass rule.
14. Two runs and two sweeps byte-identical.

## Unstated steps taken (each swept one at a time into unstated.csv)

| Step | Default |
|---|---|
| Comma | a word space |
| Page filter | $L = A or B |
| Line filter | locus type P, any subtype |
| Paragraph first line | `<%>` in the text (variant: locator `@` or `*`; also `=`) |
| Alternatives | first |
| Braces | contents kept |
| Words with `?` | kept; their uses count |
| Stratum key | includes the feature |
| Word position | index among all words of the page (variant: among words on eligible lines) |
| j choice | nearest earlier use at >= 2 back (variant: the previous use, dropped if < 2 back) |
| Next page | has any valid use (variants: any eligible use; an eligible use of the feature) |
| D' items | the i that have a main pair (variant: all eligible i with j' and y') |
| Bench units | cth ckh cph cfh |

A convention chosen only because it reproduces T935's number is labeled fitted, not independent.

## Outputs

scripts/t964_recount.py, scripts/t964_unstated.sh, results/t964/{plan.md, pairs_ZL3b.csv, pairs_IT2a.csv,
summary.csv, arms.csv, checks.csv, unstated.csv, README.md}.
