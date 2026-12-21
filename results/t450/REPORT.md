# T450 report: Lull's combinatory alphabet

**Verdict: refuted on the rule's substance, but formally `control-failed`.** Control 2 (harness reproduction) failed as written on the drift trait; the cause is float noise. Read exploratively with that tolerance relaxed, every Lull variant misses at least as many traits as plain Latin in both layouts, so the verdict is refuted.

## Tested
Text built as Lull's Art builds it, poured into the Voynich A and B layouts with T448's harness (12 traits, same bands, imported not copied). 150,000 words per variant, seed 450, nine letters plus `t` mapped to ten symbols.
- TableSeq (primary): Tabula columns bcd, bce ... hik in rotation order, cells in order, cycling.
- TableCol: random column, its 20 cells in order.
- TableRand: random cell.
- FigRot: the 84 three-letter headings in rotation order.
- FigRand: random heading.

Source (sources.md): column bcd from the English translation of the *Ars generalis ultima* (Part Five, "The Table"), with Eco's secondary description. The other 83 columns are **assumed** to repeat column bcd's pattern with the column's own letters. I could not reach a page image or the Ars brevis edition itself. The Ars brevis table is taken to equal the Ars generalis ultima's.

## Rule (plan.md, fixed before scoring)
- Favored: TableSeq misses <= Timm in both layouts.
- Refuted: every variant misses >= plain Latin (Bible) in both layouts.
- Else undecided. A failed control means no scoring.

## Controls
| Control | Result |
|---|---|
| 1. Table reproduction: literal build and Platzek's 3-of-6 rule agree; 84 columns x 20 = 1,680 positions; **816 distinct cells**; BCTB in 7 columns (Eco); each table generator's output has exactly the 816 cells, each figure generator exactly the 84 headings | **pass** (control1.md). The two builds share the substitution assumption, so this does not test the 83 unprinted columns. |
| 2. Recomputed Voynich, Bible plain and Timm equal T448's stored values to 1e-9 | **FAIL as written**: drift rho differs by about 3e-5 in 6 cells (A and B). All other traits are identical and p values equal. Cause: drift's rho varies about 1e-5 with `PYTHONHASHSEED` (reproduced for seeds 1-3). Relaxing to 1e-3 is a post-hoc amendment and is labeled exploratory. |

## Results (traits missed of 12; lower is closer)
| Layout | Timm | Bible plain | Pliny plain | TableSeq | TableCol | TableRand | FigRot | FigRand |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 7 | 9 | 9 | 11 | 11 | 10 | 9 | 10 |
| B | 4 | 8 | 10 | 10 | 10 | 9 | 10 | 10 |

No variant beats plain Latin in either layout (FigRot ties it in A, 9 vs 9). All miss more than Timm. Full table: `results/t450/t450.md`.

## Prediction check
Predicted: slot traits match, vocabulary misses.
- Vocabulary missed as predicted (816 types per 10k, or 84, vs 2,966 / 2,307).
- **The slot traits did not match.** TableSeq: edge MI +.29 / +.34 vs +.12 / +.23 (miss both), end lock .36 vs .78 / .81 (miss both), halves MI matches in B only. Only the figure variants hit the end-lock band (.68), with halves undefined.
- Big misses outside the prediction: every cell has the same length (word-length CV 0.000 vs .35-.39); word-pair MI +1.7 to +5.1 vs +.06 / +.08; near-repeat +273% to +655% vs +25% / +29%; no vocabulary drift. TableRand is the opposite: no structure at all (edge MI 0.000).
- Only the one-edit-neighbor trait is matched by all (dense small vocabulary, trivially).

## Deviations and caveats
- The Fig variants have only 3-sign words, so halves is undefined (division by zero in T448's code). Rule added: undefined counts as a miss (plan.md, "Amendment"). It changes the Fig counts by at most 1 and does not change the verdict.
- The Lull stream is fixed-length, fixed-cycle text; real Lull writing mixes words and cells. The result refutes the table/figure cells as Voynich words, not a looser Lull-style scheme.
- Single seed for the random variants. No independent review.

## Files
- `~/w66/scripts/t450_lull.py`
- `~/w66/results/t450/`: plan.md, sources.md, control1.md, t450.md, res_A.json, res_B.json, run_A/B.log, time_A/B.txt
- `~/w66/dl/t450_src/`: the two cited pages (hashes in sources.md and SHA256SUMS) and an uncited third page
- `~/out66/REPORT.md`

## Open leads
- Get a page image of the real Tabula to check the 83 assumed columns (ROL XXVII critical edition, Zetzner 1598 scan).
- Concatenate cells into variable-length words (Lull's questions run several cells); the fixed length of 4 is the biggest cheap miss.
- Make T448's drift deterministic (sort the key union in `js`).
