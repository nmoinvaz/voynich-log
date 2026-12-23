# T1676: which scribe-process questions can decide, from counts alone?

**Only (g), the paragraph lean with cells at `V` of at least .5, is decidable.** (a) and (e) come closest.

**No outcome value was computed on any transcription**: no D, no O minus E, no gap, no correlation of
real twin choices, nothing that depends on which form a token takes. The script reads a twin word as
"a token of twin t" and drops the form. Every form label is synthetic. Rule: [plan.md](plan.md).

## Forecast

`IT2a`. Share of planted copies passing at p below .01. Decidable means 97% or more. Tokens are twin
memberships: a word in two twin pairs counts twice.

| Id | Question | Units | Tokens | Plant | Forecast | Plant for 97% | Decidable |
|---|---|---|---:|---|---:|---|---|
| a | Pages on one side of a sheet share the lean | 38 sheets, 152 pages | 11,009 | side holds .5 of the lean variance | 68.8% | .70 of the variance | no |
| b | Labels lean with their page's text | 48 page x pair cells, 23 pages | 98 label, 1,905 text | label lean = text lean | 13.7% | 4.4 x the text lean | no |
| c | sh-then-q link varies by page | 201 pages | 4,351 | sd .10 | 34.3% | sd .16 | no |
| d | Short final lines drift less than full lines | 278 short lines | 386 short, 11,640 full | short D = .5 x full D | 7.5% | -1.4 x full D (drift reversed) | no |
| e | Outer against inner sheets of a quire | 11 quire x language blocks, 37 sheets | 12,059 | .3 log-odds | 53.1% | .52 | no |
| f | Hand against hand within a quire | 6 quires, 20 sheet x hand units | 2,514 | .3 log-odds | 11.1% | 1.03 | no |
| f2 | f with Currier language held | 1 block, 2 labellings | 346 | .3 log-odds | 0% | none: p cannot go below .5 | no |
| g | Lean differs between paragraphs of a page | 530 cells, 283 paragraphs, 63 pages | 7,019 | ±.6 log-odds per paragraph | 99.5% (99.0 to 100) | ±.56 | **yes** |

## Second readings (not deciding)

| Row | Forecast | Plant for 97% |
|---|---:|---|
| a, side holds all the lean variance | 99.9% | |
| b, label shares pushed to 90/10 | 4.3% | 6.1 x |
| d, short lines with no drift at all | 29.5% | |
| e, each block takes its own sign | 7.3% | .94 |
| f, each block takes its own sign | 5.6% | none up to 3 |

For (a), scaling the whole page lean up to 4 times does not reach 97% at a side share of .5.

## Controls

Pass share without the planted effect. The bar was .02.

| a | b | c | d | e | f | g |
|---:|---:|---:|---:|---:|---:|---:|
| .012 | .006 | .007 | .009 | .013 | .010 | .011 |

The secondary readings: b 90/10 .006, e own sign .009, f own sign **.021**. That last row is flagged
as unreliable. It decides nothing. f2 has no control: it cannot reach p below .01.

## How each forecast was made

All by simulation, seed 1676, one generator per copy. 1,000 copies per forecast and control, 500 per
step of the search for the 97% plant. (g) uses 10 synthetic label sets, each with 2,000 redeals and
200 copies; its search uses 5 sets and 100 copies.

| Id | Test on each copy |
|---|---|
| a | 1,999 draws of the side, leaf or cross matching per sheet |
| b | Exact redeal variance, normal tail |
| c | Exact conditional page moments, gamma tail |
| d | Permutation variance, normal tail |
| e, f | 1,999 draws of the sheet or hand labelling |
| g | T1678's: 99th percentile of 2,000 redeals, planted copies redealt within margins |

The drawing loops of a, e and f stop once p can no longer be below .01. The decision is the same.

## Assumptions

* Synthetic form odds are each twin's pooled share in T1607's `pairs.json`, shifted by a normal lean
  per page and pair. Its sd is .47 (ch/sh), .66 (o/qo) and .50 (t/k), set from T1663's published mean
  z² and `V`. On copies this gives mean z² 2.27, 4.69 and 3.05 against 2.42, 5.48 and 3.28, so the
  lean is a little small. It gives 132, 94 and 96 cells against T1663's 132, 89 and 90.
* (a), (e), (f): the page lean is noise that the test must beat. It is drawn independently per pair.
* (b): labels take the mid-line shares. Real label shares were not counted. The 90/10 row shows that
  lopsided labels lower the power.
* (c): rates are T1652's published pooled q shares (626 of 1,799 after sh, 527 of 2,555 after ch).
  The test conditions on each page's q total and does not hold the place on the line.
* (d): short means under 70% of the median paragraph-line length, 40 glyphs. Full lines are the
  non-final lines at 70% or more. The drift sizes are T1607's published `GC2a` D.
* (e), (f): the difference has one direction per pair across quires. The outer sheet is the one with
  the lowest folio. Sheets and hands come from `$Q`, `$B` and `$H` in the `IT2a` page headers.
* (f): 4,608 labellings, T465's count. It ignores that hand and Currier language mostly coincide, so
  a pass could be a language difference. f2 holds language and leaves quire F alone.
* (g): one random sign per paragraph, used for all pairs, on top of the page lean. `V` depends on
  page margins, so the cell count is the mean over the 10 label sets (T1671 had 29 cells at `V` of 2).
  This is a cross-check of T1678's own forecast, made on synthetic margins.
* Each forecast holds for the statistic named. A better statistic could have more power.

## Changes after the first values

* (d): the first run fitted each twin's drift on short and full lines together, so a ratio of 1 did
  not give equal D. Its control read .039 and its forecast 12.9%. Each group is now fitted apart.
* (g): the search for the 97% plant started at .6, which already passed. It now starts at 0.
* (g): the pages with cells were first labelled as paragraphs. Both are now counted.
* The early stop and the part files were added after a run was stopped from outside.

No plant size and no bar changed.

## Commands

From the repository root. `<dl>` is the download folder, `<scratch>` an empty folder. Python 3.14,
standard library, one process at `nice` 10. The runner detaches and writes `run.log`, whose last line
is the census exit code. It reads three committed files from `runs/i1210-t1607` and
`runs/i1255-t1652` with `git show`.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1676_run.py <dl> <scratch>/first` | 0 |
| `python3.14 -I -B scripts/t1676_run.py <dl> <scratch>/second` | 0 |
| `cmp <scratch>/first/census.json <scratch>/second/census.json` | 0 |

The two final runs are byte-identical. `census.json` here is theirs. Earlier runs were superseded.
Three did not finish: two stopped to change the code (exit 143), one stopped from outside (exit 144).
