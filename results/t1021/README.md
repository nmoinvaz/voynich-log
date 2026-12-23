# T1021 · Independent recount of T927's file-order census

**Supported, under the reviewed code's parse convention.** All 36 checks reproduce exactly
([checks.csv](checks.csv), no failing cases). The plan as written does not fix that convention.
Read literally, it gives a different edge set, 0.93% interrupted in ZL, and the 1% call flips.
That is a plan defect, not a failing check.

| Reading | Edges | Interrupted | Intervening records | Edges skipping P | Share | T927 |
|---|---:|---:|---:|---:|---:|---|
| ZL3b-n | 3,311 | 38 | 39 | 1 | 1.148% | same |
| IT2a-n | 3,277 | 37 | 38 | 0 | 1.129% | same |

Also reproduced: page counts (f11v 1 and 0, f49v 23 and 23, f75v 5 and 5, f76r 9 and 9), all eight
T707 bin cells ([bins.csv](bins.csv)), all 77 intervening records are labels, every IT2a interrupted
edge is interrupted in ZL with identical endpoint locators, the one extra ZL edge spans label
f11v.5 (`ZL3b-n.txt:518`), the f75v edge from record 7 to 10 spans two labels and counts once, and
f84v.50 is a P record skipped between f84v.49 and f84v.51.

## What was done

`scripts/t1021_recount.py` reads the two transcription files with the standard library only. It
imports nothing from the reviewed scripts. The reading in [plan.md](plan.md) was fixed before any
count. Its denominators missed (ZL 3,780 against 3,311; IT 3,821 against 3,277). I then read the
reviewed scripts, rewrote their parse steps fresh, and added one step at a time
([calibration.csv](calibration.csv)).

The match of the two edge totals is therefore a calibration to the reviewed convention, not an
independent confirmation of them. The interrupted counts, record kinds, pages, bins and locator
overlap were not tuned: they fell out of the same edge set. I did see them move while calibrating.

## Unstated steps

Effect is on the ZL3b and IT2a edge totals when the step is added in the order shown.

| # | Step the plan leaves open | Reviewed convention (used) | Effect |
|---|---|---|---|
| 1 | Which paragraphs; what starts one | Start where the text has `<%>` or the position is `@`; `*` and `=` are not boundaries; page change also starts one. `<%>` sits on 464 `+P` lines in ZL | edges 3,780 to 3,320 (ZL), 3,821 to 3,327 (IT); share 0.93% to 1.11% |
| 2 | Pages included | Only pages whose header has `$L=A` or `$L=B` | 3,320 to 3,253 (ZL), 3,327 to 3,261 (IT) |
| 3 | fRos | Dropped, because the page pattern is `f<digits>[rv]<digit>?` | 3,253 to 3,248 (ZL only) |
| 4 | When a line has an opener | First word that matches `[a-z]+` after cleaning; a line with none is dropped. The plan reading used the first word only | 3,248 to 3,311 (ZL), 3,261 to 3,277 (IT); skipped-P edges 28 to 1 and 11 to 0 |
| 5 | Dropped lines between two kept lines | Bridged: the edge joins the kept lines and counts the dropped P as skipped. Not bridging gives 3,310 ZL | none on IT |
| 6 | Apostrophes | A word with `'` fails the lowercase filter. This drops f84v.50 (`y{c'th}y`) | in step 4 |
| 7 | `{..}` | Braces removed, content kept. Removing content gives 3,312 ZL | 1 edge |
| 8 | ZL `[a:b]` and `[x]` | First alternative; `[x]` without colon keeps x. Taking `b` changes nothing | 0 |
| 9 | Commas, `<->`, `<~>` | Commas and `<->` break words; `<~>` is removed as a tag | 0 |
| 10 | Glyph units `cth ckh cph cfh ch sh` | Bench gallows count as t, k, p, f; `ch`, `sh` as units. No filter on a != b | 0 on edge totals. a != b only gives 3,064 and 3,039 |
| 11 | "Intervening" and "skipped" | Any non-P record in file order is intervening; any P record dropped from the stream is skipped; headers and comments are neither | none |
| 12 | T707 bin on a short paragraph | Index the lower line among kept lines: 1 first, 2 second, last line is `Last` only from index 3 on, else middle | bins match |
| 13 | "The rule on #530" | T530 in `tasks.csv` is an unrelated task. I used the T927, T658 and T707 rows | none |

## Verdict sensitivity

The count reproduction does not depend on the call. The 1% call does.

| Reading of "same paragraph" | ZL3b | IT2a | Call at 1% |
|---|---:|---:|---|
| Plan reading as written (step 1 to 4 absent) | 35 / 3,780 = 0.926% | 35 / 3,821 = 0.916% | not exceeded |
| Reviewed convention | 38 / 3,311 = 1.148% | 37 / 3,277 = 1.129% | exceeded |
| Reviewed, a != b only | 35 / 3,064 = 1.142% | 35 / 3,039 = 1.152% | exceeded |
| Reviewed, `=` ends a paragraph (exploratory) | 15 / 3,278 = 0.458% | 14 / 3,244 = 0.432% | not exceeded |
| Same, and `*` starts one (exploratory) | 10 / 3,273 = 0.306% | 9 / 3,239 = 0.278% | not exceeded |

Cause: on f49v, every text line carries `=P0` and only the first carries `<%>`, so the reviewed
convention treats the page as one paragraph with a label between each pair of lines. Each of its 23
edges is interrupted. Under the position codes alone those lines are separate one-line paragraphs
and the edges do not exist. The last two rows are post-hoc and exploratory.

## Files

- `scripts/t1021_recount.py`
- [plan.md](plan.md), [checks.csv](checks.csv), [calibration.csv](calibration.csv)
- [summary.csv](summary.csv), [bins.csv](bins.csv), [pages.csv](pages.csv)
- [affected.csv](affected.csv) (one row per interrupted edge, file lines), [records.csv](records.csv)

No Monte Carlo draws and no null means are involved.

## Replay

```sh
nice -n 10 python3 -I -B scripts/t1021_recount.py dl/ivtff results/t1021
```

Two runs gave byte-identical stdout and CSVs. The data files match the archive's copies by sha256.
