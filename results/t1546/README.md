# T1546: recount of T092 (line-final -m at paragraph ends)

**Verdict: supported**, under the reviewed code's parse conventions. A blind parse with my own
conventions reproduces every count and A's whole row, but B's other-line share and ratio miss by
one printed digit (20.4% vs 20.2%, 0.40 vs 0.41). Four unstated parse steps explain it; with the
reviewed code's steps every logged value and the call match. Counts, shares, ratio and Fisher p
are deterministic (no draws), so the tolerance is the printed digit.

Plan: plan.md (sha256 181f7b63...cbb3, written before any target count; not committed, since this
runner has no commit rights). Script: scripts/t1546_recount.py. Data: DL/ivtff/ZL3b-n.txt.

## Results (reviewed-code reading) against results/t127_129_092.md:36-37

| Lang | Value | Logged | Recount | Match |
|---|---|---:|---:|---|
| A | para-final lines | 234 | 234 | yes |
| A | -m share (25 words) | 10.7% | 10.7% | yes |
| A | other lines | 1,323 | 1,323 | yes |
| A | -m share (146 words) | 11.0% | 11.0% | yes |
| A | ratio | 0.97 | 0.97 | yes |
| A | Fisher p, one-sided | 0.6 | 0.5997 | yes |
| B | para-final lines | 475 | 475 | yes |
| B | -m share (39 words) | 8.2% | 8.2% | yes |
| B | other lines | 1,992 | 1,992 | yes |
| B | -m share (403 words) | 20.2% | 20.2% | yes |
| B | ratio | 0.41 | 0.41 | yes |
| B | Fisher p, one-sided | 1 | 1.0000 | yes |
| A, B | call: ratio < 1.5 so not end-marker-like | yes | yes | yes |

28 rows in checks.csv (14 per reading). Code reading: 0 fail. Blind reading: 2 fail, both B
(other_m_share, ratio), cited at results/t127_129_092.md:37.

Two-sided Fisher p, beside the logged one-sided: A 1, B 6.7e-11 (B's paragraph-final lines use -m
less, not more). T092's reading that -m saves space in crowded lines is not tested here.

## Unstated-steps table

The effect column gives the change from the reviewed-code reading when that step alone is reversed.

| Step | Blind choice | Reviewed code | Effect when reversed |
|---|---|---|---|
| Loci counted | P-type loci only | P-type (`[@+*=~&]?P\w?`) | all loci: other lines 1,572 / 2,160, counts miss |
| Language | page header `$L` | same | none |
| Paragraph-final | line text ends in `<$>` | `<$>` anywhere in the line | none |
| `[a:b]` | first alternative | first alternative | second: A other 148, B para 40, B other 404; shares 11.2%, 8.4%, 20.3% miss |
| `{...}` | keep letters | delete with letters | kept: B other 1,991 lines, 402 m; same printed values |
| `<->` / `<~>` | joins the word | word break (`<->` only) | none on these counts |
| Comma | word break | word break | none |
| Words with `?`, `@NNN;`, `'` | kept as words | dropped (only `[a-z]+` words kept) | kept: B other 407 m (20.4%, 0.40), the blind miss |

The word filter is the decisive step. When a line's last word holds `?` or a glyph code, the code
takes the previous word as line-final. Four B other-line cases flip from m to not-m:
dl/ivtff/ZL3b-n.txt:4388, :8233, :8370, :8461 (final_word_diffs.csv lists all 190 lines where
the two readings pick a different last word). The plan left these steps unstated, a plan defect
rather than a failing check. The reading was adopted after the blind counts were saved, so it is
fitted to the logged values. Under it the four steps leave A untouched.

## Loader note

T092's script parses ZL inline (it does not use the shared loaders) and deletes `{...}` with its
letters, as when it was logged. With the letters kept, the printed B row is unchanged (402 of 1,991;
20.2%, 0.41), so the call does not depend on that choice.

## Determinism

Two runs and runs under PYTHONHASHSEED 0 to 4 give byte-identical counts.csv, checks.csv and
final_word_diffs.csv; the code uses no set or dict order.

## Files

- plan.md, counts_blind.csv (first-pass counts, saved before reading the reviewed code)
- counts.csv (all readings), checks.csv, final_word_diffs.csv, run1.log
- scripts/t1546_recount.py

Before saving counts_blind.csv I printed only the first
docstring line (awk on its docstring); I read the parse code (lines 32-45, 70-80) after.
