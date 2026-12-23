# T1556: independent recount of T329 (strip the added margin glyph)

## Verdict: supported (under the committed loader)

All 43 checks in `checks.csv` match; none fails. Counts, stripped glyph tallies and the stripped and whole-word z
values reproduce. The gate outcomes follow: planted A is below 3 in the target's draw, planted B is above, no negative
reaches 3, so the call is control-failed. Two things limit this:

- The A gate is decided by one draw. In 40 own planted draws A reaches 3 in 8 (20%), mean 1.86, SD 1.00. The target's
  2.47 sits 0.6 SD above that mean. "control-failed" follows in about 80% of draws.
- The planted tolerances (4*sqrt(2)*SD, 5.6 to 7.2) are loose by the plan's own rule. They would pass most values.

Mechanism question: the Voynich stripped z (A -1.24, B 0.39, combined -0.60) is a real recount, but the planted-junction
control is weak in A, so the null result is not informative for A.

## Result table (committed loader, braces kept)

| Value | T329 | Own | Result |
|---|---:|---:|---|
| Openings A / B | 1323 / 1988 | 1323 / 1988 | exact |
| Stripped A / B | 244 / 309 | 244 / 309 | exact |
| Stripped glyphs A | y 87 o 50 s 24 d 24 t 18 sh 11 ch 9 q 9 | same | exact |
| Stripped glyphs B | y 99 d 63 s 60 t 30 o 18 p 10 l 10 r 5 | same | exact |
| z stripped A | -1.24 | -1.24 (500 draws, seed 5), -1.35 (10000) | match |
| z stripped B | 0.39 | 0.39, 0.36 | match |
| z whole A / B | -0.16 / 0.45 | -0.12 / 0.34 (500), -0.12 / 0.35 (10000) | match |
| Planted A / B | 2.47 / 4.57 | mean 1.86 (SD 1.00) / 4.28 (SD 1.27), 40 draws | match |
| Planted whole A / B | -0.08 / 0.38 | -0.10 / 0.26 | match |
| Negatives >= 3 | 0 of 10 | 1 of 400 own | match (pooled rule) |
| Combined z | -0.60 | -0.60 | match |
| Planted gate A / B | fail / pass | 8 / 40 and 33 / 40 draws >= 3 | consistent |

Deciding rows: counts, glyph tallies, z stripped (A, B), z whole (A, B), planted (A, B), negatives count, gates, call.
Tolerances are in `plan.md`. The own z uses 10,000 draws (plan said 20,000; the own z at 500 draws with T329's seed
equals T329's printed value, so the longer run is a cross-check only).

## Loader judgment

The logged values reproduce under the committed loader (letters inside `{...}` kept). With the older reader (letters
deleted, `drop/`) A counts hold but B gives 1989 openings and 313 stripped, z B -0.05 and whole -0.16, A z -1.30 and
whole -0.52. So T329 ran with braces kept. Both are reported; the judgment uses braces kept.

| Loader | A open / strip | A z | B open / strip | B z | Combined |
|---|---|---:|---|---:|---:|
| braces kept (committed) | 1323 / 244 | -1.24 | 1988 / 309 | 0.39 | -0.60 |
| braces deleted | 1323 / 244 | -1.30 | 1989 / 313 | -0.05 | -0.96 |

## Unstated steps

The report and task row leave these open. The first pass (`own_first/`, saved before the reviewed code was read) took
the choices in the "Own first pass" column. The final recount (`run1/`, `run2/`) takes the reviewed code's.

| Step | Own first pass | Reviewed code | Effect |
|---|---|---|---|
| Paragraph start | `<%>` only, page changes ignored | `<%>` or `@` locus, or a new page | B 1992 -> 1988 openings |
| Pages without `$L=A/B` (fRos, 67r1...) | skipped | skipped (header regex needs `$L=[AB]`, `f\d+[rv]\d?`) | none |
| Words with `?`, `@` or `'` | `'` removed, `?`/`@` words dropped | all dropped (`[a-z]+` only) | stripped A 248 -> 244, B 313 -> 309 with the rows above |
| `<->` gap | space | space | none |
| `<~>` | space | removed, words join | small |
| Comma | space | space | none |
| `[a:b]` | first | first | none |
| `{...}` letters | kept | kept (T796); deleted before | see loader table |
| Line i | previous line with words | previous line with words (empty lines skipped) | none |
| Vocabulary | non-initial words of all lines, per language | same | none |
| Glyph units | cth ckh cph cfh ch sh, then letters | same | none |
| Stripped rule length | remainder non-empty | at least 2 glyph units | none |
| Null strata | pairs by (paragraph, last-line flag) | same | none |
| Null SD | sample SD | population SD | negligible |
| "No self pairs" | real derangement | check compares ids that never coincide, so it never fires | large, below |
| Planted pair pool | random mid-line pairs | pairs with both words non-initial, 3n sampled and kept if the glued word passes the strip rule; stratum is the paragraph only | A planted mean 1.86 |
| Negative second word | random non-initial word of paragraph | same, drawn from second-word pool of the paragraph | none |
| Draws | one planted, 5 negatives, seeds 11, 20-24 | same | single-draw gates |

Plan defect: T329 says "no self pairs". The code's self-pair test compares a line-i word id with a line-i+1 word id, so
it is always false. Applying a real derangement (`derange/`) gives A stripped z -2.99, B 1.85, whole A -1.42, B 0.91,
planted A 4.23 (SD 3.18), B 13.81, and negatives at or above 3 in 26 of 200 (A) and 36 of 200 (B). The negative gate
fails, so a derangement null is not calibrated in these small strata. T329's identity-allowed null is the one that
reproduces its numbers.

## Hash seeds 0 to 4

`hashseeds/run_hs0.txt` to `run_hs4.txt` (3 planted seeds each) are byte-identical. Sets are used for membership only.

## Files

- `plan.md`: plan and tolerances, written before any count.
- `own_first/`: first pass under own conventions (A 1323/248, B 1992/313; z A -3.07, B 2.36; controls uncalibrated).
- `run1/`, `run2/`: final recount, byte-identical (`run.txt`, `res.json`).
- `drop/`, `derange/`: braces-deleted and real-derangement variants.
- `hashseeds/`, `checks.csv`, `compare.txt`.
- Scripts: `scripts/t1556_recount.py` (first pass), `scripts/t1556_adopted.py`, `scripts/t1556_compare.py`.

Reviewed code was read only after `own_first/` was saved. Run: `python3 -B -s scripts/t1556_adopted.py DL/ivtff/ZL3b-n.txt OUT`.
