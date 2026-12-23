# T1319 plan: independent recount of T089 (issue #922)

Committed before any count.

## Sources for the blind pass
`results/t089.md`, T089's row in `tasks.csv`, F086 in `findings.csv`, the issue body.
T089's and T087's scripts stay unopened until the blind counts are pushed.
No other write-up is opened before then.

Already seen, and not used to choose any convention:
- F086's caveat (F196), which sits in the same row.
- F839's row (T747), printed by the same search: its rerun of F086's -m shares gave 7.9% and 23.6%.
- F085, F876 and F1379, printed by the same search, and issue titles.

## Deciding rows
Exact counts must match exactly. A printed share or change matches when the exact fraction,
in points, lies within 0.05 of it (either way of rounding a tie, which is then reported).
- D01-D02: 378 short lines, 1,353 long lines.
- D03-D26: the 24 shares of the table in `results/t089.md`.
- D27-D32: the 6 line-final changes of that table, taken from unrounded shares.
- D33: one-glyph endings gain 13.8 points (F086), as other -y plus -m plus -l/-r.

F086's 7.7, 23.5, -9.1, -8.9 and its mid-line -m "near 0.5%" repeat table cells and add no row.

## Verdict
- supported: D01-D33 all match under the judged conventions.
- refuted: any of them fails under those conventions, with a concrete case.
- undecided: a check cannot run.

Judged conventions are the report's and task row's words; where they are silent, the reviewed
code's, listed in an unstated-steps table. The blind pass is reported beside it and does not decide.

## Blind conventions (my guesses)
- ZL3b; pages whose header has `$L=B`; paragraph loci (type P) only.
- `[a:b]` takes `a`; inline `<!..>` comments removed; `<->` and `<~>` split words; `.` and `,` split words.
- `{..}` braces removed, letters kept; a word holding `?` or `@NNN;` is kept as written.
- Short: 3 to 6 words. Long: 10 or more. Words counted after the split.
- Line-final: the last word. Mid-line: every word but the first and the last.
- Endings, first match wins: `dy`, `in`, `y`, `m`, `l` or `r`, other.
- Share: words with the ending over all words of that position and group.

## Order
1. Push this plan.
2. `scripts/t1319_recount.py`, run twice, push the blind counts.
3. Read T089's script, adopt its unstated conventions, rerun, toggle each convention.
4. Read closing summaries that bear on T089, write `checks.csv` and `README.md`.

## Run
Python 3.10.0 standard library, one process, below-normal priority. No decoding.
Data: ZL3b-n.txt sha256 bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc
Solver commit (not used here): 73d38a1c.
