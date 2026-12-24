# T1743: recount of T230

**Verdict: supported.** All 61 deciding values match under the reviewed code's conventions. The
marks and miss counts follow, and the T209 token counts are reproduced exactly (11,194, 22,996,
10,777, 10,495).

| Layout | Text | Glyphs | h1 | h2 | Length | SD | Missed of 5 |
|---|---|---:|---:|---:|---:|---:|---:|
| A | Voynich | 24 | 3.91 | 2.32 | 4.15 | 1.62 | - |
| A | Naibbe | 20 | 3.86 | 2.15 | 4.79 | 1.51 | 1 |
| A | Timm | 21 | 3.74 | 2.17 | 4.23 | 1.38 | 0 |
| B | Voynich | 20 | 3.85 | 2.09 | 4.62 | 1.64 | - |
| B | Naibbe | 20 | 3.85 | 2.16 | 4.80 | 1.51 | 0 |
| B | Timm | 21 | 3.74 | 2.18 | 4.23 | 1.38 | 0 |

The F230 core misses (Naibbe 7/7, Timm 7/5) match the crosses in the T209 report. They were not
recomputed: they are T209's values.

## Loader

The logged values reproduce with brace letters kept. Deleting them fails 9 deciding-type values
(all in the Voynich columns) and all four token counts. Both are in checks.csv; the deleted-brace
rows are marked non-deciding, as the plan set out.

## Blind pass

blind.txt was committed before any T230 code was read. It matched glyph types and h1 to within
0.005 bits but not h2, the Voynich word length or the token counts. unstated.csv lists why.

## Controls

T230 names no positive control. The Voynich columns and the T209 token counts served as the check
on the parse. No value depends on random draws, so no draw-based tolerance was used.

## Text slip

findings.csv line 231 (F230) says both methods "match glyph count, h1, h2 and word length". Naibbe
misses word length in layout A (4.79 against 4.15), as the same row's detail and t230.md record.
It holds for Timm in both layouts and for Naibbe only in B.

## Runs

From the repository root, each under `nice -n 10`:

| Command | Exit |
|---|---:|
| `python3 scripts/t1743_recount.py > results/t1743/blind.txt` | 0 |
| `python3 scripts/t1743_code.py results/t1743 > results/t1743/run.txt` | 0 |
| the same into `<scratch>`, compared with `cmp` | 0 |
| the same under `PYTHONHASHSEED` 0 to 4, compared with `cmp` | 0 |

run.txt, values.txt and checks.csv are byte-identical across all seven runs.
