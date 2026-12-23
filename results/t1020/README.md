# T1020: does an independent recount reproduce T921's rare-word bursts?

**Verdict: supported, with one flagged rounding defect.** Under T921's own parse convention, the recount reproduces every word and window count and every X and S: to 4 decimals against `results/t921/scores.csv` (12 of 12), to 3 decimals against `results/t921/README.md` lines 11-14. The 2-decimal values quoted in the task row and in F1016 match except ZL3b-B X_rare, quoted .13: the unrounded value is .12456, which rounds to .12. The README's .125 is a correct 3-decimal figure. The quoted .13 comes from rounding .125 a second time. The plan fixed a value within .0005 of a rounding edge as flagged, not failed.

The reproduction needs two parse steps that T921's plan does not state. Under a plain reading of the plan the numbers do not reproduce (counts differ by 100 to 200 words). That is a plan defect, not a failing check.

Plan: `plan.md` (sha256 in `plan.sha256`), written before any count. Scripts: `scripts/t1020_recount.py`, `scripts/t1020_checks.py`. Standard library only.

## Result (T921's convention, recount)

| Cell | Words | Windows | Types | X_common | X_rare | S | T921 S | 4-decimal match |
|---|---|---|---|---|---|---|---|---|
| ZL3b-B | 23,000 | 230 | 4,753 | .8467 | .1246 | -.7221 | -.7221 | yes |
| IT2a-B | 22,700 | 227 | 4,797 | .9233 | .1197 | -.8037 | -.8037 | yes |
| ZL3b-A | 11,100 | 111 | 3,185 | .5769 | .1262 | -.4507 | -.4507 | yes |
| IT2a-A | 11,000 | 110 | 3,234 | .5793 | .1466 | -.4327 | -.4327 | yes |

T921 publishes no type counts, so the type column is reported only. The null is exact (no Monte Carlo), so no call depends on draws.

## Unstated steps

I recounted first on my own reading (column P), then read `scripts/t921_burst.py` and `scripts/t865_alternation.py` `parse()` and reran on their convention (column T921).

| Step | Plan says | My reading (P) | Reviewed code (T921) | Changes a 2-decimal number or a count |
|---|---|---|---|---|
| Loci | "running text ... labels excluded" | locus type P | locus type starting with P | no |
| Page order | "page order" | file order | page names sorted as strings (f100r sorts before f10r) | yes: X_common IT2a-B .941 in file order, .923 in string order; ZL3b-A .615 vs .577 |
| Words kept | "all words" | all tokens, `?` and `@NNN;` kept | tokens not fully `[a-z]+` dropped (any `'`, `?`, `@`, digit) | yes: counts 23,100 vs 23,000 and A 11,300 vs 11,100 |
| Apostrophe | none | removed | kept, so the word is dropped | via the row above |
| `[a:b]` | none | first alternative | first alternative | second alternative changes ZL3b-B X by -.006 |
| `{..}` | none | braces removed | braces removed | no |
| Comma | none | separator | separator | joining it moves ZL3b counts by 1,600 words |
| `<->`, `<~>` | none | separator | separator | joining it moves IT2a-B X_common .948 to .905 |
| Other `<..>` | none | removed | removed | no |
| Rank ties | "ties by first appearance" (plan.md) | first appearance | first appearance | alphabetical moves X_rare by up to .005 |
| Variance | "sample variance" (plan.md) | population, null matched | sample, null matched | no (the ratio is the same; checked) |
| Ranking base | "types of the cell" | retained words | retained words | yes for X_common ZL3b-B (.846 vs .838 on all words) |
| Glyph units, fRos | none | not used; types are whole strings | not used | no |

Plan defects: "all words" contradicts the cell sizes the same plan gives, which hold only when non-`[a-z]` words are dropped. "Page order" is a string sort of folio names, not page order. Neither changes the sign or the size order of S: in all 56 grid rows S is between -.38 and -.82 and X_common exceeds X_rare. The 2-decimal values depend on both.

## Checks

`checks.csv`: 47 pass, 5 flag, 0 FAIL. The flags are four type counts T921 does not state and the X_rare rounding above (`tasks.csv:1021`, `findings.csv:1017`; T921 value `results/t921/scores.csv:5`). No failing case.

| Control | Result |
|---|---|
| Tokenizer unit cases (comma, `[a:b]`, `{..}`, `<->`, markup) | 6 of 6 |
| Exact null vs 2,000 shuffles on a 6,000-word toy text | agrees to .005 |
| ZL3b-B words shuffled 20 times | mean X_common and X_rare within .03 of 0 |
| Two runs under `python3 -I -B` | byte-identical (`determinism.txt`) |

Order of events: the primary and sensitivity counts ran before the controls were run and kept. Controls passed before any number was scored against T921.

## Files

`plan.md`, `plan.sha256`, `checks.csv`, `grid.csv` (all variants and both conventions, 4 cells each), `determinism.txt`, this file.

## Limits

Manuscript only, A and B cells. The Bible reference, gates, and calls of T921 are not recomputed. This recount does not test whether the S threshold is right, only the numbers.
