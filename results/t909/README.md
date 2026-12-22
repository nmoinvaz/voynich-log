# T909 · Independent recount of T897

[Issue 512](https://github.com/nmoinvaz/voynich-log/issues/512) · [Plan](plan.md) ·
[Checks](checks.csv) · [Scores](score.csv) · [Unstated steps](unstated.csv)

**Supported.** Reimplemented from `results/t897/plan.md` and `README.md` alone, with no T897 code opened,
the recount reproduces all 8 rows of `results/t897/score.csv`: every count exactly, expected counts and
odds to 6 decimals, and p to 10 significant figures. `score.csv` here is byte-identical to T897's.

| Decisive number | T897 | T909 | Match |
|---|---|---|---|
| ZL3b last: flags / matched targets | 29 / 83 | 29 / 83 | yes |
| ZL3b last: expected | 23.99 | 23.987551 | yes |
| ZL3b last: MH odds | 1.390 | 1.390452 | yes |
| ZL3b last: upper p | .1187 | .1186779938 | yes |
| IT2a last: flags / matched targets | 28 / 84 | 28 / 84 | yes |
| IT2a last: expected | 22.81 | 22.810805 | yes |
| IT2a last: MH odds | 1.408 | 1.408107 | yes |
| IT2a last: upper p | .1094 | .1093624177 | yes |

## What ran

| Step | Result |
|---|---|
| Source sha256 (ZL3b, IT2a, GC2a) | match T847's `sources.csv` |
| Parent keys (equal positive token counts in all three readings) | 1,960 (A 850, B 1,110), identical to `results/t847/parents.csv`, with the same section and slot count per key |
| Eligible lines (at least 3 slots, ZL and IT fully a-z) | 1,780 targets, 10,519 internal slots |
| Balanced shifts, derived by equal glyph stream and different spans | f76r.32, f111v.32, f116r.14, same as `results/t847/offsets.csv` |
| Exact null rejection and power at odds 2, from the recomputed margins | cutoffs 31 and 30, .0454189819 / .8583776661 and .0410414797 / .8485005993, match `gate.csv` |
| Toy convolution against brute-force enumeration | equal for x = 0 to 6 |
| Checks | 133 run, 0 fail, so `checks.csv` lists no failing case |
| Replay | two runs byte-identical (score, checks, parent keys, unstated) |

Exit codes were 0 throughout.

## Unstated steps

The plan leaves these parse steps open. Each row of `unstated.csv` is a full rerun with one convention
changed. Every first convention reproduces. Four alternatives fail loudly, so the match is not vacuous.

| # | Step | Convention used | Alternative and effect |
|---|---|---|---|
| U1 | Token separators | `.`, `,`, `<->`, `<~>` split | commas joined: 2,078 parent keys. Drawing marks joined: 1,647 keys |
| U2 | Line key | page id and numeric line, type P only, one per key | any locus type: 2,364 keys |
| U3 | `[a:b]` and `{..}` | first alternative, ligature content kept | second alternative: 1,772 eligible lines, rows shift |
| U4 | Comments, `<%>`, `<$>` | removed | not varied |
| U5 | Unreadable | any character outside a-z after U3 | not varied |
| U6 | Section | ZL page `$L`, A or B | not varied |
| U7 | Glyph tokenizer | greedy: cth, ckh, cph, cfh, then ch, sh, then letters | benches split: ZL last strata 76, not 78 |
| U8 | Class columns | first glyph by right column, last by left | swapped: 226 informative strata, not 78 |
| U9 | Empty tokens | dropped | kept: no change on these data |
| U10 | Balanced shift | equal stream and counts, spans differ | agrees with T847's three lines |
| U11 | T653 subset | the `T653` column of `results/t847/parents.csv` | see below |

U11 is not independent. T653 needs GC readability through T637's learned conversion, which cannot be
rebuilt from the plan text. The four `T653` rows therefore take T847's published key set as input.
They match, but they test the downstream counting, not the key set.

## Limits

- The check shares T897's inputs: the same files, and T847's published parents for the T653 subset.
  It does not test whether a flag measures transcription disagreement or whether strata are exchangeable.
- The `cells` column of `score.csv` has no stated meaning in the plan. Counting nonempty strata matched it.
- T897's code was not read after the recount. The conventions above reproduce its numbers, which is
  the only evidence that they are its conventions.

## Replay

```sh
python3 -I -B scripts/t909_recount.py ~/Source/voynich-log/dl results/t909
bash scripts/t909_unstated.sh ~/Source/voynich-log/dl results/t909/unstated.csv
```

The script reads `results/t847` and `results/t897` tables only to compare.
