# T1361: independent recount of T365 (issue #964)

**Verdict: supported.** All 66 deciding values of T365 match to the last printed digit, and all ten calls
follow (AH end undecided, the other nine refuted). This holds under the reviewed loader's paragraph rule,
which the report does not state. Under ZL3b's own `<%>` and `<$>` marks, B herbal is unchanged but
B biological has 86 paragraphs, not 89, and five of its values differ. Its calls do not change.

## Recount

| Row | Paragraphs | First: top, count, share, top 3 | Last: top, count, share, top 3 | Other: first / last |
|---|---:|---|---|---|
| A H | 179 | tchor 4, 2%, 7% | daiin 21, 12%, 17% | daiin 4% / daiin 7% |
| A P | 44 | pcheol 2, 5%, 9% | daiin 3, 7%, 11% | daiin 7% / dy 4% |
| B B | 89 | pol 4, 4%, 9% | shedy 5, 6%, 12% | sol 4% / oly 4% |
| B H | 66 | pchedar 3, 5%, 11% | chey 3, 5%, 11% | daiin 5% / okam 3% |
| B S | 285 | tchedy 6, 2%, 6% | chedy 7, 2%, 6% | daiin 6% / am 3% |

## B biological

| Value | Report and loader rule | ZL3b marks (blind reading) |
|---|---:|---:|
| Paragraphs | 89 | 86 |
| First top share (pol) | 4% | 5% |
| Last top 3 | 12% | 13% |
| Other first share (sol) | 4% | 3% |
| Other last share (oly) | 4% | 3% |

The loader opens a paragraph at any `@` locus, even without `<%>`. Three B biological lines do that:

- `dl/ivtff/ZL3b-n.txt:5082` (f84r.37) splits the paragraph ZL marks from f84r.36 to f84r.46.
- `dl/ivtff/ZL3b-n.txt:5148` (f84v.42, the single word `okar`) and `:5153` (f84v.46, the single word
  `okchdy`) open two paragraphs in an `@Pb` block that has no paragraph marks.

So three of the 89 "paragraphs" are not paragraphs by ZL's marks.

## Unstated steps

Taken from the reviewed code (`t130_133.zl_lines`, `t325_oddity_screen.build`, `t362_square.layout_units`,
`t365_paragraph_formulas.py`). "Failing" counts the deciding values that differ when only that step is
flipped. No flip changes a call. Full list in `unstated.csv`.

| Step | Convention judged | Other choice | Failing |
|---|---|---|---:|
| Paragraph start | `<%>`, `@` locus, or the page's first line; `<$>` ignored | `<%>` to `<$>` only | 5 |
| Paragraph start | as above | no `@` | 4 |
| Paragraph start | as above | also after `<$>` | 0 |
| Loci | P types only | all loci | 23 |
| `,` | splits words | joins them | 14 |
| Reference lines | not opening (first word), not closing (last word) | neither | 3 |
| Unreadable edge word | next readable word of the line | drop the line's edge | 2 |
| `[a:b]` | first reading | second | 1 |
| `<->` | splits | joins | 0 |
| `<~>` | joins | splits | 0 |
| `@nnn;` glyph | word unreadable | glyph deleted | 0 |
| `{...}` | letters kept | letters dropped | 0 |
| Line with no readable word | skipped when placing edges | kept | 0 |
| Pages | `f<n>r/v` only (no fRos) | all | 0 |

Also from the code, with no other choice to flip:

- Section is the page header's `$I`, layout its `$L`; pages without `$L` are left out.
- A paragraph never crosses a page.
- A top share divides by the paragraph count; a reference share by the other lines counted.
- A tie for the top word goes to the word seen first.
- Percents are Python's `.0%` format. No value sits on an exact half, so exact rounding agrees.

## Notes on the report

- The A herbal paragraph-first top word is a three-way tie (tchor, pchor, tshol, 4 of 179 each). The
  report and F373 name only tchor.

## How independent

- Before the blind pass I read issue #964, `results/t365.md`, the T365 task row, the F373 row, the lines of
  #425 and #388 that name T365 or F373, and my own handover notes from earlier recounts (general IVTFF
  pitfalls, nothing on T365). #425 says T365's verdicts hold under ZL's second readings.
- The blind pass (commit a8efe035, `blind/`) matched four of five rows and every call. B B differed.
- The judged reading is fitted to the reviewed code where the report is silent. It is not a second,
  independent confirmation of those conventions.
- After the counts were committed, T365's own loader gave the same 25 word lists as the recount, in order,
  and its script reprinted `results/t365.md` (`against_reviewed.csv`).
- The input is byte-identical to the file the reviewed code reads
  (sha256 bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc).

## Files and runs

- `checks.csv`: the judged reading, 66 of 66 match.
- `blind_checks.csv`: the blind switches on the current script, 61 of 66, failing cases as file:line.
- Negative control: four changed report values fail, and only those.
- Two runs are byte-identical. All exit codes 0. One process at below-normal priority.
- Recount and compare use Python 3.10.0, standard library. `t1361_reviewed.py` alone uses Python 3.14,
  since T365's import chain needs 3.12 or later.
- solver/ last changed at 73d38a1c. This task does not use it.

```sh
python3 -I -B scripts/t1361_recount.py DL results/t1361
python3 -I -B scripts/t1361_recount.py DL OUT --blind
python3 -I -B scripts/t1361_compare.py DL results/t365.md results/t1361
py -3.14 -I -B scripts/t1361_reviewed.py DL results/t365.md results/t1361 RESEARCH
```

`DL` is the ledger's `dl/` folder, `RESEARCH` the voynich-research checkout.
