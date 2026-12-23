# T959 · Independent recount of T939's recto and verso line counts

**Supported.** Rebuilt from the T939 plan and README and the ivtff files, with no T939 or T787
code read or run before the recount, every number reproduced: the 46-sheet list with each
sheet's recto and verso sums, X = 23, 16 verso wins, 7 ties, p = .3368 (exact fraction
46287190367/137438953472), and the 4:1 power .9645 (.96 to 2 decimals). Both pilot hashes match.
ZL3b and IT2a give the same result. [Plan](plan.md), [checks](checks.csv).

| Quantity | T939 | T959 recount | Same |
|---|---:|---:|:-:|
| Eligible leaves (ZL3b, IT2a) | 81, 81 | 81, 81 | yes |
| Sheets: one leaf / two leaves | 11 / 35 | 11 / 35 | yes |
| Recto wins X / verso wins / ties | 23 / 16 / 7 | 23 / 16 / 7 | yes |
| Two-sided p, exact | 46287190367/137438953472 | same | yes |
| Rejection region at n = 39 | not stated | X <= 12 or X >= 27 | n/a |
| False-call probability | .02370 | .023702702470 | yes |
| Power at 4:1, recto plant | .96450 | .964504509994 | yes |
| Power at 4:1, verso plant | .96450 | .964504509994 | yes |
| Pilot hash ZL3b | e8d1727a...05ef | e8d1727a...05ef | yes |
| Pilot hash IT2a | 42cf8c82...60ae | 42cf8c82...60ae | yes |
| f106r P lines ZL3b / IT2a | 47 / 46 | 47 / 46 | yes |
| Sheet T/4 recto, verso (ZL3b, IT2a) | 98, 96 / 97, 96 | same | yes |

The sheet list, the two-leaf sums and each leaf's H, L, I tags were also compared row by row
against T939's `sheets.csv` and `leaves.csv` after the recount: 46 of 46 sheets and 81 of 81
leaves agree in both readings. The tie sheets are A4, B4, F3, G2, O1, T5, T6 in both. The p
value was computed two ways (binomial sums, and a convolution of 39 fair flips) and agrees.

## Checks run

29 checks, 0 failing the rule, 1 auxiliary difference (below). Every number is exact
(`fractions`), so no call depends on Monte Carlo draws. Not reproduced: T939's 200-draw gate
counts (8, 191, 193 of 200 and so on), which depend on `Random(939)` and its code. They are
sampling estimates of the exact probabilities above, and the exact values clear the gate
(size .0237 <= .05, powers .9645 >= .80). Not checked: the gate's commit at 7fa25135 and the
toy fixtures, which need the reviewed code or git history.

Auxiliary difference (outside the rule, not a failing check): `excluded.csv` lists f116 for
IT2a as `missing_face`. In IT2a, `f116r` ([IT2a-n.txt:5394](../../dl/ivtff/IT2a-n.txt)) has no
`f116v` header, so under the plan's "with a corresponding v" it is not a candidate. In ZL3b,
f116v exists and has no P line (`no_P`). Sheets and counts are unaffected.

## Unstated-steps table

The plan leaves these open. Under the convention listed, the numbers reproduce. Each is a plan
defect to report. None changes a count.

| # | Step the plan leaves open | My reading | Reviewed code's convention (read after recount) | Effect on numbers |
|---|---|---|---|---|
| 1 | What a "P line" is | Locus type after the comma, minus its one leading symbol, starts with P | `[@+*=&-](P\w?)` after the comma | None: 0 P loci in either file fall outside it; `;` alternates 0 |
| 2 | Counting empty or damaged P lines | Count every P locus line | Count every match | None: no P line has empty text |
| 3 | Header tag syntax (`$Q=A`) and a missing tag | Split on `=`, drop `$`; missing tag is empty and fails "nonempty" | `$Q` keys, same | None |
| 4 | "Ordinary leaves matching f[0-9]+r" | Exact `f\d+r`; multi-panel names such as f67r1, f68r2 never match | Same pattern (its header regex admits panels but the leaf rule drops them) | None |
| 5 | How f101 and f116 are listed | f101 dropped by name; f116r in IT2a has no v, so not a candidate | f101 `joined_panels`; IT2a f116 `missing_face` | Listing only (see above) |
| 6 | Sheet key and leaf ID form in the hash | Key `(Q, B)` as strings, leaf IDs without the side letter, e.g. `f8`; 12 variants tried, only this one matches both pilot hashes | Same | Hash match needs this form |
| 7 | Lexical order of leaf IDs | Sorted as full names (`f8r`), then side letter dropped | Not stated | None: sorting full names or stripped IDs gives the same order for all 35 two-leaf sheets in both readings |
| 8 | Which leaf's tags define the sheet | Recto header (equal to verso by the plan's rule) | Same | None |
| 9 | n for the power | Observed untied count 39, held fixed; a call is p <= .05 in the planted direction | Same | Power .9645; any-direction power differs by 4e-11 |
| 10 | Rounding of p and power | Exact fractions, rounded at print | 12-digit decimals | None |
| 11 | Glyph units, apostrophes, `[a:b]`, `{..}`, commas, `<->`, `<~>`, fRos | Not applicable: only locus lines are counted, no text is parsed | Same | None |
| 12 | The "rule on #542" | Taken as the T939 task row; no separate text read | n/a | The sign test and gate wording in the row match the plan |

Row 11 matters for the rule's stated parse steps: line-count tests never parse text, so those
conventions cannot move these numbers. The plan's caveat stands: P records can differ in
length and number of words, and drawing area is not held.

## Files

- [scripts/t959_recount.py](../../scripts/t959_recount.py): independent recount, writes the CSVs below and `recount.json`.
- [scripts/t959_compare.py](../../scripts/t959_compare.py): reads T939's CSVs after the recount, writes `checks.csv`.
- `sheets_ZL3b.csv`, `sheets_IT2a.csv`, `leaves_*.csv`, `excluded_*.csv`, `recount.json`, `checks.csv`.

Replay (two runs were byte-identical, hashes of every CSV and the JSON):

```sh
cd ~/v/vr
nice -n 10 python3 -I -B ~/w562/scripts/t959_recount.py ~/w562/dl/ivtff ~/w562/results/t959
nice -n 10 python3 -I -B ~/w562/scripts/t959_compare.py ~/w562/dl/ivtff ~/w562/results/t959 ~/w562/results/t939
```
