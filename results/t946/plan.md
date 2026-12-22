# T946 plan: does an independent recount reproduce T936's in-word glyph repeats?

Script `scripts/t946_recount.py`. Written before any R or D is computed. Review only: T936's and T865's scripts are not imported or run.

## Hypothesis
T936's B statistics (D -.137 ZL3b-B, -.134 IT2a-B; A -.068, -.063) follow from its stated rule when recomputed without its code.

## Rule rebuilt from T936 plan.md and README.md
* Cells: ZL3b-n and IT2a-n, A and B by page `$L`, running text (paragraph loci, `P*`), labels excluded. Target sizes: IT2a-A 11,081, IT2a-B 22,797, ZL3b-A 11,194, ZL3b-B 23,002 words.
* Glyphs: `ch` and `sh` are one glyph; every other letter is one glyph.
* Types: distinct spellings in the cell with 4 or more glyphs.
* R: share of those types in which some glyph occurs at two positions at least 2 apart.
* Null: glyphs of the types of each glyph count are pooled and shuffled among the types of that count (within word-length classes). Null mean = expected R over such shuffles. D = R - null mean.
* Manuscript cells only. No Bible, gates or plants.

## Parse
The plan states only "T865 parse, all words, labels excluded". Steps it leaves open: apostrophes, `[a:b]`, `{..}`, commas, `<->` and `<~>`, other `<..>` tags, `?` and `@NNN;` words, rare glyph units (cth ckh cph cfh), fRos, which loci count as running text.

Order of work:
1. Parse from the plan alone, with the choice that best reproduces the stated cell sizes. Cell sizes are the only parse check the plan gives.
2. Where that leaves a cell size off, read the reviewed code's parse (T865 `parse`, T859 glyph pattern, T936 `Lex`), adopt its convention, and list each such step in the unstated-steps table.
3. Judge every number under the adopted convention.

## Null
Exact, not Monte Carlo. For a length class with n types of L glyphs drawn from a pool of N glyphs with counts c_g, a shuffled type is repeat-free when each glyph appears once, or twice side by side. P(repeat-free) = sum_k (L-k)! * [x^k y^(L-2k)] prod_g(1 + c_g(c_g-1) x + c_g y) / (N)_L. Null mean R = 1 - sum_L n_L P_L / n_types. Check: 20 Monte Carlo shuffles (T936's draw count) and 1,000 shuffles, to give the shuffle error of a 20-draw mean.
Sensitivity (not the rule): pool across all lengths instead of within a class.

## Decision rule
* SUPPORTED if every R reproduces exactly (integer counts of types and repeat types equal T936's R to 3 decimals, and each cell's R from my counts matches the README's R) and every D matches the README within shuffle error, to 2 decimals (|my D - README D| < .005, and the README D within the 1,000-shuffle band of my null).
* REFUTED if one fails under the reviewed code's reading of the unstated steps, with a concrete case (file:line of the failing case in checks.csv).
* UNDECIDED if a check cannot run.
* An unstated step is a plan defect to report, not a failing check.

## Checks (checks.csv)
Per cell: words, types of 4+, repeat types, R, exact null mean, D; the README values; match flags. Each failing case gets a file:line (the locus in the ivtff file for a parse disagreement; the README row for a number).

## Not done
No decoding; no Bible; no gates. All four cells are scored; nothing is chosen after seeing a result except what the unstated-steps table lists.
