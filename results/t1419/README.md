# T1419: recount of T066

**Verdict: supported.** All eight deciding values in results/t066.md and F062 match under the
reviewed conventions with the loader as it ran when T066 was logged (`{...}` deleted).

| Value | T066 | Recount, logged loader | Recount, committed loader |
|---|---:|---:|---:|
| A cells | 73 | 73 | 72 |
| A rho | +0.46 | +0.46 | +0.45 |
| B cells | 72 | 72 | 72 |
| B rho | +0.62 | +0.62 | +0.62 |
| Timm cells | 65 | 65 | 65 |
| Timm rho | +0.12 | +0.12 | +0.12 |

Both Voynich values exceed the printed language maximum (+0.09) by 0.2 or more under either loader.
The five languages' rows were not recounted. No tolerance was changed.

The committed scripts/t066_stream.py no longer prints results/t066.md:3 and :11. It gives A 72 cells
and +0.45. With the brace line of vx.py set back in memory (scripts/t796_rerun.py, `discard`) it
prints the whole report. F062 was not among the findings T792 flagged, so T796 did not rerun it.

## Blind pass

Counted and pushed before any T066 code was read: glyph units, every locus, braces kept, average
ranks. It gave A 72 cells +0.47 and B 73 cells +0.64, so all four Voynich values differed. The
calls held in every blind variant (blind.tsv). The differences are all unstated steps
(unstated.csv, variants.csv).

## Unit

Neither the report nor the row names the glyph unit. The reviewed code counts cth, ckh, cph, cfh, ch
and sh as one glyph each. In single EVA letters, under the same conventions, A has 59 cells and
+0.57, B 67 cells and +0.63.

## Unstated steps

One change at a time from the reviewed conventions (unstated.csv):

- Paragraph loci only, and numbered folios only.
- `<~>` is removed, so the words on both sides join.
- Only a-z words are kept, and their neighbors are paired across a dropped word.
- Cells are only those pairs seen at least once across a space.
- Tied ratios take ordinal ranks in order of first occurrence, not average ranks. A has 12 cells
  and B 8 cells with no within-word occurrence, all tied at 0. With average ranks A prints +0.47.
- The Timm text and its cut into lines of 8 words.

The printed +0.46 for A therefore depends on the tie order. The call does not.

## Text slips

- findings.csv:63 (F062, caveats): "language lines cut every 8 words" leaves out that the Timm text
  is cut the same way (scripts/t066_stream.py:29).

## Runs

From the worktree root, one process, `nice -n 10 python3.14 -I -B`. REPO is
~/Source/voynich-research and DL is ~/Source/voynich-log/dl.

| Command | Exit |
|---|---:|
| scripts/t1419_recount.py results/t1419/blind.tsv | 0 |
| scripts/t1419_recount.py <scratch>/blind2.tsv | 0 |
| scripts/t1419_reviewed.py results/t1419 | 0 |
| scripts/t1419_reviewed.py <scratch>/r2 | 0 |
| (in scripts/) t066_stream.py REPO x x DL | 0 |
| (in scripts/) t796_rerun.py REPO x DL discard t066_stream | 0 |

`cmp` of the two runs of each recount script exits 0. The last two runs came after the recount was
written and are a cross-check only. They printed the Voynich and Timm rows from this repo's code and
the language rows from the files in DL; the language rows are not judged here.
