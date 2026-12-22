# T857 plan: independent recount of T843 (paragraph size against word length)

Written before any check was run. Source for the rule: `results/t843/plan.md` and `README.md` only. T843's scripts are read after the recount, for set iteration and the stratum filter, and never imported.

## Hypothesis
T843's combined rho (ZL3b -.318, IT2a -.303) and restricted rho (-.318, -.327) follow from its stated rule when recomputed without its code.

## Favored over the strongest alternative
Strongest alternative: the numbers depend on an unstated reading choice or on a code defect (set order, stratum filter, counts), so an independent reading of the text gives other counts or other rho.
Favoring: my counts (paragraphs, strata, restricted n) match, and rho matches scores.csv and beside.csv to 3 decimals (|diff| <= .0005), for the same reading of the plan.

## Independent reimplementation (stdlib only, script `scripts/t857_recount.py`)
- Files: `dl/ivtff/ZL3b-n.txt`, `dl/ivtff/IT2a-n.txt`. Page tags `$I`, `$L` from the `<f..>` header.
- Paragraph: P-text loci (second locus character `P`, any subtype). A new paragraph starts at an `@` or `*` locus, or at the first P line of a page. `+` and `=` lines continue it. Non-P lines are skipped.
- Words: strip `<...>` comments and tags, resolve `[a:b]` to the first branch, drop `{}` braces. Separators `.` `,` and `<->`. A word counts if it matches `[a-z]+`.
- x = words in the paragraph; paragraphs under 10 words dropped. y = mean glyph length per word, `ch` and `sh` one glyph (mean over the paragraph's words).
- Strata = `$I` x `$L`; strata with under 8 paragraphs dropped. Spearman rho with mid-ranks; combined = tanh(sum (n-3) atanh rho / sum (n-3)).
- Restricted: y from the paragraph's lines without its first and last line; paragraphs with 3+ lines and 10+ words left; x = full paragraph size.
- Post hoc split: x = lines, x = words / lines.
- Extras (secondary, loose): one-sided permutation p with 10,000 draws; 95% bootstrap interval with 2,000 draws; neither uses T843's seeds, so only agreement within sampling noise is asked.

## Declared variants for what the plan leaves open
V1 (primary): comma splits words; a token must be entirely `[a-z]+` after resolving (tokens with `?` or `@nn;` dropped).
V2: tokens are scanned with `[a-z]+` findall (a `?` splits a token into pieces).
V3: commas join words (uncertain space ignored).
V4: `<->` joins instead of separating.
V5: strata drop applied again to the restricted set (restricted only).
V6: restricted y over all interior words kept per paragraph, but 10+ words counted on the full paragraph.
Each variant is a different reading of the written rule, not a tuning step. If no variant matches, report the best and the gap.

## Checks (checks.csv)
1. Paragraphs of 10+ words per reading, and kept paragraphs: 236 in 6 strata, both readings.
2. Stratum sizes and keys, listed.
3. Combined rho, ZL3b and IT2a: matches scores.csv to 3 decimals.
4. Restricted rho and n_restricted: matches scores.csv to 3 decimals; n compared exactly. Plausibility: n_restricted cannot exceed the number of 10+ word paragraphs.
5. beside.csv / README split: lines and words-per-line rho, ZL3b and IT2a, to 3 decimals.
6. p_neg <= .0005 level and interval near [-.442, -.188], [-.423, -.172] (within .03).
7. Script read: set iteration order, stratum filter, anything unsorted that changes results (file:line).

## Decision rule
- supported: every check passes (under one declared variant that is consistent across checks).
- refuted: any check fails with a concrete case (file:line, or a count or rho mismatch beyond .0005).
- undecided: a check cannot run.
Exploratory: anything beyond these checks is labeled so.

## Not done
No decoding. T843 scripts not imported or edited.
