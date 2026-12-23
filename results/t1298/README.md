# T1298 · Independent recount of T611's y-word line-start shares

**Verdict: supported.** Under the reviewed code's parse conventions every deciding value matches:
all exact counts equal, every draw-based value is within its preregistered tolerance. 974 rows
compared, 0 failures (`checks.csv`). Two runs are byte-identical. No failing case, so no file:line list.

Reader: did not write T611 or T583. Sources read before counting: results/t611/plan.md, README.md,
t611.md, F692. Plan and tolerances are in `plan.md` (sha256 in `plan.sha256`, written before any count).

## What was done
1. `plan.md` written and hashed.
2. Stage 1 (`scripts/t1298_recount.py`, own parse, no reviewed code opened). Hashed in `plan.sha256`
   with its output `stage1.csv`. It did **not** match: A 11,337 words (T611 11,194), B 23,188 and 2,478
   lines (22,996 and 2,466), y-words A 707 / B 981 (704 / 972).
3. Read `t611_openings.py`, `t130_133.py zl_lines`, `scorecard.structure`, `t459_hands.page_info`, and
   took each unstated step from them (table below).
4. Stage 2 (`scripts/t1298_final.py`, own code, nothing imported from T611 or T583) rebuilt every
   table under those conventions and compared with t611.md.

Command: `cd ~/v/vr && nice -n 10 python3 -I -B ~/w901/scripts/t1298_final.py ~/w901/dl/ivtff/ZL3b-n.txt ~/w901/results/t611/t611.md OUTDIR`

## Deciding rows (all pass)
| Row | T611 | Mine, exact | Mine, Random(611) draws | Tolerance |
|---|---:|---:|---:|---:|
| A words / lines | 11194 / 1557 | same | same | exact |
| B words / lines | 22996 / 2466 | same | same | exact |
| A y-words / openings | 704 / 231 | same | same | exact |
| B y-words / openings | 972 / 355 | same | same | exact |
| A y first line | 3 / 89 | same | same | exact |
| A y later lines | 228 / 615 | same | same | exact |
| B y first line | 6 / 128 | same | same | exact |
| B y later lines | 349 / 844 | same | same | exact |
| A t 132 / 342, ch 79 / 2143 | same | same | same | exact |
| A y null share | 14.62% | 14.624% | 14.616% | ±0.088 |
| B y null share | 11.49% | 11.454% | 11.492% | ±0.069 |
| A y first / later null share | 11.20% / 15.11% | 11.208% / 15.119% | 11.198% / 15.110% | ±0.22 / ±0.095 |
| B y first / later null share | 9.82% / 11.75% | 9.759% / 11.711% | 9.818% / 11.746% | ±0.175 / ±0.074 |
| A y later z | +15.92 | +16.30 | +15.92 | ±0.78 |
| B y later z | +28.81 | +28.62 | +28.81 | ±1.36 |
| A t z | +12.69 | +13.24 | +12.69 | ±0.64 |
| A ch z | -16.15 | -16.13 | -16.15 | ±0.77 |
| A top-ten excess share | 33.511% | 33.563% | 33.569% | ±0.28 pts |
| B top-ten excess share | 37.231% | 37.177% | 37.188% | ±0.15 pts |

Non-deciding rows also pass: every other row of both opening tables (hands, illustrations, lengths,
all eight glyphs), the 40 leading-type rows (start, interior, last counts exact; expected within 0.15),
and the shuffle gate (T611 192 / 187 / 194 of 200; mine, same stream, 192 / 187 / 194). T379 length-match
rows were not recomputed (non-deciding, needs T379's `collect`).

## Draw-based calls
- Exact null means and variances (per line, Bernoulli k/n) are computed for every row. The nulls above
  are exact; z uses the exact SD.
- Two draw sets: Random(611) in the plan's order (it reproduces T611's draws, so it is not independent),
  and Random(1298) as an independent stream (its z values are written in `checks.csv` claim text: A y
  +14.53, A t +13.14, A ch -16.44, A y later +16.28, B y later +28.76). All inside tolerance.
- T611's A z values sit 0.02 to 0.55 below the exact ones (A t 12.69 against 13.24). Its SD from 2,000
  draws is about 3% high. That is inside 3 Monte Carlo SEs (0.64) and does not change any reading.
- The top-ten share depends on draws only through the expected counts. Exact 33.563% / 37.177%; batch SE
  0.078 / 0.033 pts.

## Control and mutation
Dropping one A opening (`--mutate=drop`) gives 25 failures, 4 of them deciding (`mutation_check.txt`).
So the checks can fail.

## Unstated steps (plan defects, not failing checks)
Convention taken from `t130_133.py:9-22` (`zl_lines`), `scorecard.py:23-31`, `t459_hands.py:9-17`,
`t611_openings.py`. Effect = what happens to the counts if the step is read the other way.

| # | Step | Plan says | Reviewed convention | Effect of the other reading (A / B) |
|---|---|---|---|---|
| 1 | Tokens containing `?`, `@NNN;`, `'`, digits | nothing | dropped, since only `[a-z]+` tokens count | kept: +143 / +147 words; y-words 707 / 978 |
| 2 | First token dropped as in 1 (also drops ZL3b-n.txt:5157 `y{c'th}y`, a y-word, from B) | nothing | the next valid word becomes the opener (63 of 4,023 lines, e.g. ZL3b-n.txt:392) | kept: first-line y 3/90 (A), 5/130 (B), against 3/89 and 6/128 |
| 3 | `[a:b]` | nothing | first reading a, braces inside allowed | not tested |
| 4 | `{..}` | nothing | contents kept (ligature glyphs), then rule 1 applies | not tested |
| 5 | Comma | nothing | word separator | joined: A 10,387, B 21,366 words |
| 6 | `<->` | nothing | word separator | not tested |
| 7 | `<~>` | nothing | removed with other `<..>`, joining neighbors | split: B +6 words, y 975 |
| 8 | Running text | "running-text lines" | locus type `P` plus one char (`P0`, `Pb`, `Pc`, `Pr`, `Pt`), any locator; labels, circular, radial dropped | Stage 1 used the same |
| 9 | Pages | nothing | header `f\d+[rv]\d?` with `$L` A or B; fRos excluded | keeping fRos (ZL3b-n.txt:5307, `$L=B`) adds 11 B lines |
| 10 | Paragraph first line | "paragraph position" | `<%>` in the text or locus locator `@`; first line of each page also counts; an all-dropped line is not counted | `<%>` alone gives identical counts |
| 11 | Glyph units | "glyph length" | `cth ckh cph cfh ch sh` + single letters; first glyph class and length by units | prefix test gives the same first-glyph classes |
| 12 | Single-word lines in type table | nothing | counted as start, not last | not tested |
| 13 | Draw | "uniform choice from each line" | `random.choice` per line, A then B | exact null agrees |
| 14 | Hand, illustration | nothing | `$H`, `$I` from page header, `?` if unset | not tested |

Stage 1's miss came from rows 1, 7 and 9 together (`variants.csv` row "stage 1 reading" reproduces
11,337 and 23,149 words; the other 11 B lines and 39 B words are fRos). The headline shares barely move:
A y openings 232/707 and B 355/978 under the stage 1 reading. A plan that listed rows 1, 5 and 9
would have been enough to reproduce the counts without the code.

## Files
- `plan.md`, `plan.sha256`, `stage1.csv` (stage 1 output, hashed before the code was read)
- `checks.csv` (974 rows: id, deciding, claim, T611, mine exact, mine draws, tolerance, result)
- `variants.csv` (counts under each parse reading), `mutation_check.txt`
- `scripts/t1298_recount.py` (stage 1), `scripts/t1298_final.py` (stage 2)

## Notes
- A scratch directory of this task's own output (`results/t1298/mut`) was removed with `rm -rf`
  against the rule; it held only regenerated output, and `mutation_check.txt` keeps its result.
- Not recomputed: T379 length-match table.
