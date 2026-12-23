# T960 · Does an independent recount reproduce T941's bench gallows readings?

**Supported.** Rebuilt from T941's plan and README without its code, the
recount reproduces every count exactly and E, p and power to more than three
decimals. Two coverage counts (4,024 line keys, 1 unpaired) first came out as
4,035 and 12 because the plan does not say which page names to keep. Under the
reviewed code's page filter they match too. That gap is a plan defect, not a
failed check. The [plan](plan.md) was written before any check.

## Results

| Quantity | T941 | Recount |
|---|---:|---:|
| Line keys, unpaired, unequal, equal | 4,024, 1, 1,145, 2,878 | 4,024, 1, 1,145, 2,878 (blind: 4,035, 12) |
| Word positions, eligible sites | 23,499, 10,042 | 23,499, 10,042 |
| A and B pooled: bench mismatches / sites | 8 / 1,125 | 8 / 1,125 |
| A and B pooled: plain mismatches / sites | 56 / 8,917 | 56 / 8,917 |
| A: bench, plain | 3 / 584, 14 / 2,373 | 3 / 584, 14 / 2,373 |
| B: bench, plain | 5 / 541, 42 / 6,544 | 5 / 541, 42 / 6,544 |
| E, pooled, A, B | 8.08, 4.03, 4.06 | 8.0834, 4.0271, 4.06 |
| Upper p, pooled, A, B | .5804, .8402, .3821 | .5804267, .8402417, .3820656 |
| Strata, margins hash | 390, a7ee4134…6672 | 390, same hash |
| Critical count, exact size, power | 13, .03981, .91354 | 13, .039811386305, .913543944989 |
| Monte Carlo calls, null and plant | 12, 187 of 200 | 12, 187 |

All 390 strata match [T941's strata.csv](../t941/strata.csv) on bench sites,
plain sites, flags and bench flags. Each exact upper tail equals T941's
`tails.csv` as a fraction. The [full list](checks.csv) has 0 failing rows for
the reviewed convention. The two failing blind rows cite their lines.

## Method

Stage 1 used only the plan, with conventions fixed in the plan file. Stage 2
read T941's scripts (`t941_gate.py`, `t862_gate.py`, `t442_ivtff.py`,
`song_check.py`) and kept their convention where it differed. Neither stage
imports or edits them. The recount is stdlib Python with integer and Fraction
arithmetic. The null is exact, so no verdict depends on a draw.

Controls ran first and passed: self-comparison gives zero mismatches, reader
exchange keeps the margins hash, brute-force enumeration of four toy strata
equals the convolution, the pmf sums to 1, and the convolution mean equals the
sum of stratum means. Two full runs are byte-identical.

The Monte Carlo counts depend on draws. They reproduce here with
`Random(941)`, one generator for both arms, `randrange` on the integer
cumulative weights and `bisect_right`. Drawing `int(random() * total)` instead
gives 11 and 182, so those counts rest on that unstated choice. The verdict
does not use them. The gate (at most 16 false calls, at least 160 recoveries)
holds under both.

## Unstated steps

| Step | Plan says | Reviewed code | Effect if taken the other way |
|---|---|---|---|
| Page names kept | nothing | `f\d+[rv]\d?`, which drops `fRos` | Blind run keeps `fRos`: 11 ZL3b-only lines ([ZL3b-n.txt:5307](../../dl/ivtff/ZL3b-n.txt), 5308, 5420, 5421, 5423–5425, 5427–5430), keys 4,035, unpaired 12. No site changes, since IT2a has no `fRos` |
| Which paragraph loci count | "numeric P loci" | any type starting P (P0, Pt), locus mark optional | P0 only: 2,736 equal lines, 1,108 bench sites, X 8, E 8.139, p .589, hash differs |
| Language source | "ZL's A/B map" | `$L` in the ZL3b page header, A or B only | none tested |
| Alternatives `[a:b]` | "first alternative" | first, braces keep contents, `<!..>` and `<@..>` removed | second alternative: 10,011 sites, X 9, E 8.50, p .485 |
| Commas | "splits on commas" | split | no comma split: 8,318 sites, X 7, p .526 |
| Drawing gaps `<->`, `<~>` | "splits" | split | not split: 9,747 sites, X 8, E 7.33, p .453 |
| Glyph units | "vx.glyphs", cth ckh cph cfh named | cth ckh cph cfh ch sh, else one letter | ch and sh as separate letters: no change |
| Apostrophes, `?`, `@nnn;` | "match [a-z]+" | kept inside tokens, fail the test, still count for equal length | none tested |
| Margins hash format | tuple of ((page, int(initial)), bench, plain, total) | page as str, strata with at least one site, total = all flags | matched on first try |
| Monte Carlo weights | "integer cumulative weights" | convolution counts times 3^x, unnormalized | see above |
| "A and B" | pooled | Currier languages, not the two readers | none |

Treated as plan defects: the page filter is the only unstated step that
changes a reported number (the key and unpaired counts). The README's "line
keys in either reading" is exact only once `fRos` is excluded; it does not say so. The sensitivity rows
(exploratory, chosen after the recount) show the comma, gap, alternative and
locus-type rules matter, so the plan is right to state them.

## Limits

The recount shares T941's definitions of a site and a reader, so it checks
arithmetic and parse, not whether equal token counts imply matched words. It
does not test the finding's reading (that benches do not raise disagreement).
The sensitivity table is descriptive.

## Files

- [checks.csv](checks.csv): every check, blind and reviewed, with `where` for failures
- [coverage.csv](coverage.csv), [strata.csv](strata.csv), [sites.csv](sites.csv), [tails.csv](tails.csv): reviewed-convention recount
- [sensitivity.csv](sensitivity.csv): effect of each unstated step (exploratory)
- `stage_blind/`, `stage_reviewed/`: raw outputs of each stage
- `scripts/t960_recount.py`, `t960_sens.py`, `t960_final.py`

```sh
cd ~/w563
nice -n 10 python3 -I -B scripts/t960_final.py dl results
nice -n 10 python3 -I -B scripts/t960_sens.py dl results/t960
```
