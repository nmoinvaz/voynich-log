# T1011: independent recount of T910 (issue #614)

## Verdict: supported

Under the reviewed code's conventions (reading R2), pages, paragraphs and words reproduce exactly in all four
cells, and every sampled-null excess matches T910's to 2 decimals of a percent. The plan's own reading did not
reach this alone: two parse steps were unstated, and one RNG convention (the offset range) was unstated. All three
are in the table below. Plan: `plan.md`, frozen before any check; deviations are appended there.

## Acceptance

| Cell | Pages | Paragraphs | Words | Excess, sampled null | T910 | Exact-null excess |
|---|---|---|---|---|---|---|
| ZL3b A | 82 | 202 | 8,886 | 2.29% | 2.29% | 2.28% |
| IT2a A | 83 | 208 | 8,755 | 2.56% | 2.56% | 2.58% |
| ZL3b B | 73 | 466 | 22,295 | 3.76% | 3.76% | 3.73% |
| IT2a B | 74 | 467 | 22,051 | 4.60% | 4.60% | 4.65% |

All 12 count checks and all 4 excess checks are `ok` under R2 (`checks.csv`).

## Real and null counts (R2)

| Cell | Real pairs | Sampled null mean | Exact null mean | Exact minus sampled, in SE |
|---|---|---|---|---|
| ZL3b A | 1,831 | 1790.088 | 1790.232 | +0.15 |
| IT2a A | 1,756 | 1712.194 | 1711.796 | -0.42 |
| ZL3b B | 7,897 | 7610.821 | 7613.274 | +0.60 |
| IT2a B | 7,646 | 7309.784 | 7306.179 | -0.94 |

The exact null, a mean over offsets 1..n-1 of every page, is within 1 SE of the 1,000-draw mean in every cell.
The sampled excess therefore carries up to 0.05 points of draw noise (IT2a B: 4.60% sampled, 4.65% exact). T910's
2-decimal figures depend on its seed. The effect itself does not: the exact excess is 2.28, 2.58, 3.73 and 4.65%.

## Unstated steps

Taken from `scripts/t910_par.py` and `scripts/t806_tie.py`, read after the recount.

| # | Step | Plan reading | Reviewed code | Effect |
|---|---|---|---|---|
| 1 | Paragraph start | `<%>` or locus marker `@`, `*` | `<%>` anywhere in the line (after comments are removed), or the page's first P line. Markers alone start nothing. | Marker-only start gives 17 pages, 45 paragraphs (ZL A). Marker or `<%>`: ZL B 467, IT B 468 paragraphs, not 466, 467. |
| 2 | Comment before `<%>` | not considered | `<!N><%>` counts as a start | Without it, pages such as ZL3b f85r2 lose paragraphs. |
| 3 | `@NNN;` glyph codes | word dropped as unreadable | word kept, each code its own letter | ZL A 8,828 words without, 8,886 with. |
| 4 | `<~>` | stripped like other tags | same as `<->`, a gap that splits words | ZL B f34r (`ZL3b-n.txt:1403`): 84 words become 90. Closes 22,289 to 22,295. |
| 5 | `[a:b]` | first reading | first reading, `'` if empty | none |
| 6 | Word split | `.`, `,`, `<->` | whitespace, `.` and `,` | none in counts |
| 7 | `{}` and `'` | `{}` removed | both removed | none in counts |
| 8 | Unreadable | `?` in the word | `?` in the first reading | none |
| 9 | Short paragraphs | dropped, then pages need 2 | same order | keeping them breaks IT A (221 paragraphs) |
| 10 | Page language | `$L` of the page header; no `$L` is neither arm | same | inheriting breaks page counts |
| 11 | Rotation offset | `randrange(n)` | `randrange(1, n)`, 0 never drawn | Changes the draw stream. Not isolated from steps 4 to 8, but R1 misses T910's sampled excess in all four cells and R2 hits all four. |
| 12 | Draw loop | per draw, then pages in file order | same | none |
| 13 | Null mean | mean of 1,000 | `statistics.mean`; sd is `statistics.stdev`, n-1 | none |
| 14 | RNG seed | `random.Random('910:' + label)` | `random.Random(f'910:{READING}:{LANG}:real')` | none |
| 15 | C pooling | pooled pairs over a fixed denominator | sum of k(k-1) over paragraphs | none: denominator is constant over draws |

## Reading R1 against R2

R1 is the plan's reading plus steps 1 to 3. R2 adds steps 4 to 8 and the offset range of step 11.

| Cell | R1 excess, sampled | R1 excess, exact | R2 excess, sampled | T910 |
|---|---|---|---|---|
| ZL3b A | 2.24 | 2.26 | 2.29 | 2.29 |
| IT2a A | 2.53 | 2.56 | 2.56 | 2.56 |
| ZL3b B | 3.75 | 3.76 | 3.76 | 3.76 |
| IT2a B | 4.66 | 4.64 | 4.60 | 4.60 |

R1 fails five checks, all listed in `checks.csv` with file:line: ZL B words (22,289 against 22,295, from
`dl/ivtff/ZL3b-n.txt:1403`, f34r, sizes [84, 59] against [90, 59]) and the four sampled excesses. The excess
failures are a draw-stream difference (offset 0 allowed). They are not a different parse.

## Ladder

`ladder.csv` gives pages, paragraphs and words per cell for each single change from the plan's ladder, each
applied alone to the base reading, then cumulative variants ending in R2. Only the cumulative variants reach all
twelve margins.

## Reproduce

```
py -3.10 -I scripts/t1011_recount.py --out results/t1011                 # checks.csv, cells.json
py -3.10 -I scripts/t1011_recount.py --phase ladder --out results/t1011  # ladder.csv
```

Three runs (two with `-I`, one without) are byte-identical for `checks.csv` and `cells.json`; `ladder.csv` is
identical across two runs. Python 3.10 standard library only, one process.

| File | sha256 |
|---|---|
| checks.csv | 4957edb24cfea04bacef7d2ab03f538ee728ea4ea38f4aa6a412c71e0c11e849 |
| cells.json | 767ea74443af4cab5f517bbf0904d41e53d0b993c90a6fcf19396ab07d2c89eb |
| ladder.csv | 444b17adc343f530a84e5eadcaf40d1d86311a40a248987f9bf6d9fc6d67973c |
