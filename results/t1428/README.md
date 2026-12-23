# T1428: independent recount of T049 (change types linking one-off neighbors)

**Verdict: supported, judged under the logged-era loader (`{...}` and its letters deleted).**
Every deciding value (4 pair counts, 24 shares, 12 ratios, 2 chi-squares, row order, call) matches T049's printed digits: 0 failures in 50 checks (`checks.csv`, reading `pass2_R_bracedrop`).
Under the committed loader, which keeps the letters inside `{...}`, T049's counts do not reproduce (28 of 50 checks differ), but the call holds.

Runner: Fly sprite voynich-sprite1 (not the named laptop). Python 3 standard library, one process, nice 10. Data `dl/ivtff/ZL3b-n.txt`, byte-identical to `voynich_20261028/data/ZL3b-n.txt`. No draws, nothing Monte Carlo. Two full runs are byte-identical (sha256 of every CSV compared).

## How the recount ran
1. `plan.md` fixed the rule, a first-pass convention for every unstated step (P0) and the tolerances (all exact) before any count.
2. First pass (`pass1_*`), written without opening `t049_change_types.py` or `vx.py`: P0 matched the adjacent A count (559) but not the rest (34 of 50 checks differ with letters kept, 40 with braces deleted).
3. Then I read `scripts/t049_change_types.py`, `scripts/vx.py` and `song_check.TOK`, re-implemented their conventions in my own code (`scripts/t1428_recount.py`, no import of theirs) and reran (`pass2_*`).

## Results

| Reading | A adjacent | A far | A chi-square | B adjacent | B far | B chi-square | Checks failed |
|---|---:|---:|---:|---:|---:|---:|---:|
| T049 logged | 559 | 11872 | 4.3 | 850 | 27540 | 9.2 | |
| **Logged-era loader (braces deleted), reviewed conventions** | 559 | 11872 | 4.3 (4.2989) | 850 | 27540 | 9.2 (9.1540) | 0 of 50 |
| Committed loader (braces keep letters), reviewed conventions | 550 | 11450 | 2.9 | 844 | 27211 | 9.2 (9.2386) | 28 of 50 |
| First pass P0, letters kept | 559 | 11638 | 2.6 | 896 | 27776 | 10.7 | 34 of 50 |
| First pass P0, braces deleted | 571 | 12056 | 3.1 | 901 | 28115 | 9.9 | 40 of 49 |

Shares and ratios under the judged reading (all equal T049's printed values): A top type sub at start 39.0% vs 35.9% (1.09); B top type indel at start 28.4% vs 25.3% (1.12). Largest and smallest ratios: 1.14 (B sub at end) and 0.84 (B sub at mid); none near 2 or 0.5. Both chi-squares are far below 20.515 (5 df, p = .001).
Under the committed loader the ratios stay between 0.84 and 1.15 and the chi-squares are 2.9 and 9.2, so the call (not adjacency-specific) follows under both loaders.

## Unstated steps

"Effect" is the change in A / B adjacent and far counts when my first-pass choice is replaced by the reviewed code's choice, one step at a time, cumulatively (exploratory ladder, `pass1_P0` then `pass2_X1`, `X2`, `X3`).

| Step | Reviewed code's convention (used) | My first-pass choice | Effect |
|---|---|---|---|
| `{...}` | Logged era: group and its letters deleted. Committed `vx.lines`: braces removed, letters kept | letters kept | Decisive. 559/11872 and 850/27540 reproduce only with letters deleted; letters kept gives 550/11450 and 844/27211 |
| Locus lines | Paragraph loci only (`[@+*=~&]?P\w?`) | every locus (labels, rings, circles) | A 559 to 552 adj, 11638 to 11465 far; B 896 to 848, 27776 to 27236 |
| Words kept | Only `[a-z]+` after cleaning; a word with `?`, `@NNN;` or `'` is dropped whole | split or keep such words | A 552 to 550 adj, 11465 to 11450 far; B 848 to 844, 27236 to 27211 |
| `<~>`, `<%>`, `<$>`, `<!..>` | Deleted with no separator, so `<~>` joins its neighbors | `<~>` splits | Included in the row above |
| `<->`, `,` | Word break | Word break | none |
| `[a:b]` | First alternative | First alternative | none |
| Glyph units | `cth ckh cph cfh ch sh` single, else one letter | same | none |
| Indel position | First index where the shorter word departs from the longer, so the rightmost of a run of equal glyphs | leftmost deletion | Counts unchanged; moves repeated-glyph indels from start to mid or end; chi-square A 2.64 to 2.85, B 10.74 to 10.80 |
| Pair window | Same page, words flow across line breaks, offsets 1 and 10 to 50 | same | none |
| Page and language | Header `<fNNr/v + one optional digit>` with `$L=A` or `$L=B` on the header line | same | none |
| Types in the chi-square | Types with adjacent + far at least 10; all six qualify in A and B | all six | none |
| Single-unit word | A one-unit substitution is "start" | same | none |
| Ratio | Adjacent share over far share, unrounded | same | A flag only: from rounded shares four A/B ratios differ by .01 (not used) |
| Table order | Descending adjacent count | same | none |

## Plan defects (reported, not failing checks)
- The task row, the hypothesis and F080's first clause say "slot and glyph-pair types". The code computes the glyph pair for each change (`c[2]`) and then discards it: counts and chi-square use the six position types only. F080's own last field says "change classes by position only, glyph identity not split". The claim tested is therefore six position types; a glyph-pair claim was not tested.
- T049's printed values hold only under a loader that T796 later replaced. F080 and `results/t049.md` do not say which loader. Under the committed loader the A count falls from 559 to 550 and A's chi-square from 4.3 to 2.9; the call does not change.
- The rule's decision threshold ("more than 2x and p < .001") is checked here with the 5 df critical value 20.515 on the chi-square and a 0.5 to 2 band on the ratios.

## Files
- `plan.md`: rule, first-pass choices, tolerances, deciding rows (written before the first count).
- `pass1_P0.csv`, `pass1_P0_bracedrop.csv`: first-pass counts.
- `pass2_R_bracedrop.csv` (judged), `pass2_R.csv` (committed loader), `pass2_X1_prefix.csv`, `pass2_X2_prefix_Plines.csv`, `pass2_X3_prefix_Plines_az.csv` (exploratory ladder).
- `checks.csv`: every check, with target `results/t049.md:line` and own `results/t1428/<file>.csv:line`. The judged reading has no failing case; failing cases of the other readings are listed with file:line.
- `scripts/t1428_recount.py`, `scripts/t1428_checks.py`.

Reproduce, from `~/w1031`:
```
T1428_PREFIX=pass1_ python3 -I -B scripts/t1428_recount.py dl results/t1428 P0 P0_bracedrop
T1428_PREFIX=pass2_ python3 -I -B scripts/t1428_recount.py dl results/t1428 R R_bracedrop X1_prefix X2_prefix_Plines X3_prefix_Plines_az
python3 -I -B scripts/t1428_checks.py results/t1428 results/t049.md
```
