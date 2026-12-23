# T1492: independent recount of T279 (per-feature page overdispersion)

**Verdict: supported, under the reviewed code's conventions.** Every deciding value matches (46 of 46 deciding checks pass, no failing case), and the control outcomes and the call follow. The draw set of T279 (seed 1, 20 permutations) reproduces every printed cell exactly. The stated rule alone does not fix the feature set: a blind first pass built only from the reports and the task rows was close but did not match exactly (one deciding cell outside tolerance, one Timm page count off by one) until the unstated steps were taken from the code (tables below).

Nothing is committed (no credentials on this sprite). `plan.sha256` and `blind.sha256` fix the plan and the blind counts before the code was read.

## Order of work
1. `plan.md` and its tolerances written before any count.
2. Blind pass (`scripts/t1492_run.py`, `t1492_count.py`, `t1492_load.py`; output `blind/`): features guessed as 12 glyph, 8 first, 8 last, 8 two-glyph start, 8 two-glyph end, 10 word, 1 length, glyph share pooled per page, Latin letters as written. Hashed in `blind.sha256` before reading any reviewed script.
3. Read `t279_breadth.py`, `t253_pages.py`, `vx.py`, `t130_133.zl_lines`, `scorecard.structure`, `slot_types.bible`, `t223_solver3.pliny`, `t255_e_habit.over_all`.
4. Recount under those conventions with own code (`scripts/t1492_conv.py`, `t1492_check.py`): 20 replicate sets of 20 permutations (seed 1 is the reviewed code's set, seeds 2 to 20 give the draw spread).

## Blind pass against the printed values
The blind pass (feature split guessed, glyph share pooled per page) came close but not exactly. Judged by the plan's tolerances it fails one deciding cell and shows differences in others; its feature definitions do not match the reviewed ones, which the rule requires exactly.

| Text | Quantity | Printed | Blind | Within tolerance |
|---|---|---:|---:|---|
| Voynich B | glyph group median | 6.8 | 8.3 | no (tolerance 0.75) |
| Voynich A | share > 4 | 24% | 29.5% | yes (8.9) |
| Latin Bible | share > 2 | 53% | 45.5% | yes (10.7) |
| Voynich B | median | 5.69 | 6.03 | yes (0.49) |
| Timm A, Timm B | page count | 112, 51 | 111, 51 | A off by one (exact match required) |

Page counts A 114 and B 82 matched only after fRos was left out (otherwise B 83). The convention pass fixes all of these.

## Unstated steps (plan defects, not failing checks)
| Step | Not stated in T279, T253 or the rows | Reviewed code's convention (used) |
|---|---|---|
| Feature split of the 55 | counts per family | 14 glyph, 8 first glyph, 6 last glyph, 8 two-glyph starts, 8 two-glyph endings, 10 whole words, plus word length; chosen per text by frequency, ties by first occurrence |
| Glyph feature value | share per word or pooled | per word: count / word length; page value = mean over its words |
| Glyph units | which clusters | cth ckh cph cfh ch sh as one unit, other letters single; Latin: each character |
| Overdispersion | the weights | sum over pages of n_p (m_p - m)^2, divided by its mean over 20 permutations of all words pooled across pages (page sizes kept), the same 20 permutations (Random(1)) for all 55 features |
| Group membership | "word" group | prefix match: "word length" is in the word group; "starts with" and "start " in start; "ends with" and "ending " in end |
| Quartiles | method | statistics.quantiles(n=4), exclusive; printed share is x/55 rounded to a whole percent |
| Page set | which loci and pages | paragraph loci (P, any prefix) of folios `f<digits>[rv][digit]` with $L=A or B, pages with >= 30 words; fRos is excluded by the folio pattern (it would make B 83) |
| ZL markup | | [a:b] takes a; `<->` and `,` are word breaks; other `<...>` deleted; letters in {...} kept; words with any character outside a-z dropped; no apostrophe or drawing-gap handling beyond that |
| Brace loader | logged vs committed | T155 (before T253 and T279) already kept brace letters, so the logged and the committed loader are the same; no second reading was needed |
| Timm | page cut | words as written without non a-z characters; consecutive cut to the Voynich page sizes, pages under 30 words dropped (A 112, B 51; T253 counts 52 for B because it keeps non-empty partial pages) |
| Pliny | text | books 20 to 27, note, bibl and head removed, j to i and v to u, [a-z]+ words; 78,499 words as in the source note |
| Latin Bible | text | `<seg>` text, NFC, lowercase, runs of letters, first 60,000 words (cap), v and j kept; B page sizes use the first 22,996 words |
| Draws | what the draw count is | 20 permutations, seed 1, one set per text (draws = 20; own spread from 20 replicate sets) |

## Deciding results (own = mean over 20 replicate sets; target = printed)
| Text | Pages | Share > 2 own / printed | Share > 4 own / printed | Median own / printed | Seed-1 set prints identically |
|---|---:|---|---|---|---|
| Voynich A | 114 | 82.7 / 82 | 25.2 / 24 | 3.11 / 3.26 | yes |
| Voynich B | 82 | 97.0 / 98 | 76.6 / 76 | 5.76 / 5.69 | yes |
| Timm, A sizes | 112 | 77.2 / 76 | 34.5 / 35 | 3.17 / 3.15 | yes |
| Timm, B sizes | 51 | 88.8 / 89 | 62.2 / 62 | 4.82 / 4.82 | yes |
| Pliny 20-27 | 82 | 7.9 / 9 | 0 / 0 | 1.44 / 1.42 | yes |
| Latin Bible | 82 | 52.1 / 53 | 0 / 0 | 2.03 / 2.06 | yes |

Group medians quoted in F281 (own mean / printed, glyph / start / end / word): B 6.94 / 5.98 / 5.49 / 3.87 vs 6.8 / 5.9 / 5.4 / 3.9; Timm B 8.20 / 4.62 / 4.83 / 2.02 vs 8.2 / 4.6 / 4.7 / 2.1; Bible 2.27 / 1.95 / 2.14 / 1.37 vs 2.3 / 2.0 / 2.1 / 1.3. All within tolerance. Full list in `checks.csv` (83 rows, `deciding` column Y or N).

Tolerance: 4 * sqrt(2) * SD across the 20 replicate sets (SE_target = SE_own, both 20 draws) plus half the last printed digit; shares at 0 use the pooled rule (about 7.7 points). One note: Timm A share > 4 has SD 0 across replicates (35% in all), so its pooled tolerance is wide; under the strict half-digit tolerance it also passes (own 34.5 against 35).

## Controls and call
| Check | Own | Result |
|---|---|---|
| Pliny < Bible < Voynich B on share > 2 | 7.9 < 52.1 < 97.0 | follows |
| Voynich B share > 4 above 50%, Pliny and Bible under 5% | 76.6 / 0 / 0 | follows |
| Timm B between Voynich A and B on share > 2, within 15 points of Voynich B on share > 4 | 88.8 in [82.7, 97.0]; 62.2 vs 76.6 | follows |
| Glyph group highest and word group lowest in Voynich B, Timm B, Bible | yes in all three | follows |
| T250 model row | taken as printed (0 and 0, median 1.22); not recomputed, its generator needs the T241 settings file and model code outside this recount | not checked |

The call of F281 (broad variation, led by glyph counts, below the word; Timm of the same shape; Latin texts narrow) follows from the recounted numbers. F281 stays descriptive: it says nothing about why pages differ.

## Exploratory rows (checked, not deciding)
Quartiles, top 5 lists (the seed-1 set gives the printed names and values for all six texts), group medians of Voynich A, Timm A and Pliny: all pass. Top-5 membership over replicate sets is in `conv.json` (`rank_counts`); features near the cut (for example Timm and Voynich A fourth and fifth) swap between draw sets, so a top-5 list is only as firm as one 20-draw set.

## Determinism
- Run 1 and run 2 of `conv.json` are byte-identical (cmp), and two runs of the checker give an identical `checks.csv`.
- No set or dict order matters (Counter ties follow first occurrence in the text, which is fixed). The seed-1 statistics are identical at hash seeds 0 to 4 (`hashseeds.csv`).

## Files
`plan.md`, `plan.sha256`, `blind/` and `blind.sha256` (first pass), `conv.json`, `conv.log`, `checks.csv`, `hashseeds.csv`, `README.md`; scripts `scripts/t1492_load.py`, `t1492_count.py`, `t1492_run.py` (blind), `t1492_conv.py`, `t1492_check.py`.

Run: `nice -n 10 python3 -I -B scripts/t1492_conv.py dl timm/timm_generated_text.txt OUT reps=20`, then `python3 -I -B scripts/t1492_check.py . OUT/conv.json OUT`.

## Open leads
- The T250 model row was not recomputed; a recount needs the T241 json and the T250 generator.
- T279 does not state its feature split or per-word share definition; adding them to the report would let a blind reader reproduce it.
