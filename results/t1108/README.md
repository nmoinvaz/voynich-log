# T1108: does an independent recount reproduce T772's plant-stem restart test?

**Supported.** Rebuilt from the T772 plan, README and F864 alone, the recount gives the same 569 ZL3b
line pairs, the same 92 seven-pair total, the same expectations (82.5 and 86.6), the same O/E ratios
(1.12 and 1.06) and the same control (118 against 66.6, O/E 1.77). Every check passes (0 of 52 fail).
IT2a matches too (572 units, 92, E 81.8 and 86.1).

Two interval tops differ from the published ones at two decimals under my own seed. Both fall within
3 Monte Carlo standard errors (see below). With T772's seed and rank rule on my units, all eight interval
ends match its score files to 1e-9.

## Results (ZL3b, Currier A and B; seed 1108, 10,000 exchanges, 2,000 bootstrap draws)

| Quantity | Published | Recount | Seeds mean (sd, 10 reruns) | Check |
|---|---:|---:|---:|---|
| Line pairs of a paragraph | 3,314 | 3,314 | | exact |
| No gap on the upper line | 2,743 | 2,743 | | exact |
| Dropped: opener / restart / lower unreadable | 1 / 0 / 1 | 1 / 0 / 1 | | exact |
| Units | 569 | 569 | | exact |
| Pages, line n first, line n+1 split | 104, 106, 451 | 104, 106, 451 | | exact |
| Restart, page exchange: O | 92 | 92 | | exact |
| E | 82.5 | 82.475 | | one decimal |
| O/E | 1.12 | 1.1155 | | two decimals |
| Interval | 0.97 to 1.26 | 0.978 to 1.265 | top 1.258 (.0044) | top within 3 SE |
| p | .062 | .0650 | .0651 (.0024) | within 3 SE |
| Restart, class held: E | 86.6 | 86.633 | | one decimal |
| O/E | 1.06 | 1.0619 | | two decimals |
| Interval | 0.99 to 1.15 | 0.986 to 1.140 | top 1.141 (.0021) | top within 3 SE (2.5) |
| p | .053 | .0506 | .0505 (.0019) | within 3 SE |
| Control opener, page exchange: O, E, O/E | 118, 66.6, 1.77 | 118, 66.58, 1.772 | | exact / rounded |
| Control interval | 1.57 to 1.97 | 1.58 to 1.97 | | within MC |

Expectations are exact (a double sum per page, and per page x opener glyph), not drawn. Only the
intervals and p values depend on draws. IT2a rows are in `checks.csv`.

Class-held interval top: published 1.1451, recount 1.1398 (seed 1108), seed mean 1.1406 with sd 0.0021.
The published value sits 2.1 sd above my mean, so the rounded strings differ (1.15 against 1.14). Page
top: published 1.2599, recount 1.2650 (1.27 rounded), seed mean 1.2583 (sd 0.0044). The "match to two
decimals" reading of the interval-top rule would fail on these two cases under seed 1108. The draw rule
in the hypothesis (3 SE) passes. With `Random(772)`, `choices(pages, k=n)` and ranks 50 and 1950, my
units give 0.9712 to 1.2599 and 0.9894 to 1.1451, identical to T772's score file.

## Unstated steps (plan defects, not failing checks)

The T772 plan hands the parse to T762's loader, T770's paragraph split and T658's classes without
stating them. I fixed my conventions in `plan.md` before any count, then read the reviewed code.

| # | Step | Plan | Reviewed code | My primary | Effect when changed |
|---|---|---|---|---|---|
| 1 | Glyph units | silent | `cth ckh cph cfh ch sh` single units | same | none |
| 2 | Apostrophe | silent | dropped | dropped | none |
| 3 | `[a:b]` | silent | first alternative | first | second alternative: 567 units, same 92, E 82.68 |
| 4 | `{..}` | silent | braces dropped, content kept | same | none |
| 5 | `@NNN;` | silent | one unit | one opaque unit | none |
| 6 | Comma | silent | word break | word break | joining: identical output |
| 7 | `<->` | "drawing gap between two words" | flags next readable word, needs an earlier word | same | none |
| 8 | `<~>` | silent | deleted, text joins | joins | as a break: identical output |
| 9 | Which gap | "first gap" | first flagged word | same | none |
| 10 | Paragraph | "as T770 splits them" | `<%>` starts, `<$>` ends, page change splits (T760 `marked`); `@` loci do not start | same | `@` also starts: 3,312 pairs, same 569 and 92; `*`/`=` codes instead: 570 units, O 90, E 79.5 |
| 11 | Tail lines `Pt` | silent | kept as lines | kept | dropped: 567 units, O 92, E 82.55 |
| 12 | Opener class | "page x class" | T658's 12 classes, others pooled | exact first glyph | none (E equal to 1e-9) |
| 13 | Bootstrap | "2,000 whole-page draws" | resample pages holding a unit; ratio of summed per-page O and E | same | none |
| 14 | Interval ends | silent | sorted ranks 50 and 1950 | linear interpolation | not measured; T772's rank rule on my units reproduces its file exactly |
| 15 | p value | silent | one-sided exchange tail | one-sided, (k+1)/(N+1) | not tested; reproduces the published floor .0001 |

Steps 10 and 12 are the ones a reader cannot guess: a different paragraph rule moves the units and the
total. The plan should name the `<%>`/`<$>` rule and the 12 classes. No step I fixed in advance needed
changing after reading the code, so the reviewed convention and my primary give the same numbers.
Variants 3, 6, 8, 10 and 11 were run before the code was read and are exploratory.

## Deviations from the brief

- Commit was not possible for this runner. `plan.md` has sha256
  `747c63e71e1c34f80efdcbdf91c3ccd00f5c29003a98cc7d8db18a02fe51de59`, recorded in every summary
  file. Its mtime precedes the first count. This does not meet "committed before any count".
- Before the plan was written, I opened the first lines of `results/t772/notes.md` and `t772.md`
  (beyond README, plan and F864). They showed T772's unit-table counts (3,314 pairs, 106, 451) and the
  control row. No convention was set from them, but the unit-table rows are not blind confirmations.
  The 569, the 92 and the expectations were not in what I read.
- The T772 scripts were read only after the primary counts were written.
- Not independent of T772's authors on the same data: both use the same ZL3b and IT2a files.

## Files

- `plan.md`: plan, conventions and decision rule
- `checks.csv`: 52 checks, 0 failing
- `summary_primary.json`, `units_{ZL3b,IT2a}_primary.csv`: counts and every unit with file line
- `summary_var_*.json`, `summary_reviewed_conv.json`, `units_*_var_*.csv`: exploratory parse variants
- `summary_primary_rerun.json`, `units_*_primary_rerun.csv`: byte-identical rerun (the tag field differs)
- `seeds_{ZL3b,IT2a}.json`: 10 reseeded runs; `replay_seed772.json`: T772's draw rule on my units
- Scripts: `scripts/t1108_recount.py`, `t1108_seeds.py`, `t1108_replay.py`, `t1108_checks.py`

## Reproduction

```sh
cd ~/v/vr
nice -n 10 python3 -I -B -u ~/w711/scripts/t1108_recount.py ~/w711/dl/ivtff ~/w711/results/t1108 --tag primary
nice -n 10 python3 -I -B -u ~/w711/scripts/t1108_seeds.py ~/w711/dl/ivtff ~/w711/results/t1108 ZL3b   # and IT2a
nice -n 10 python3 -I -B -u ~/w711/scripts/t1108_replay.py ~/w711/dl/ivtff ~/w711/results/t1108
python3 -I -B ~/w711/scripts/t1108_checks.py ~/w711/results/t1108 ~/w711/results/t772
```
The solver was not used.
