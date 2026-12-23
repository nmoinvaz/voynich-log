# T1427 plan: recount of T086 (gallows at paragraph starts, F084)

Written before any count.

## Run setup

- The coordinator assigned this run to the Mac mini, with Python 3.14 (`-I -B`, `nice -n 10`, one
  process). The issue names surface-laptop-4 and Python 3.10. Standard library only.
- Data: `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt`, sha256
  `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`.
- Read before this plan: issue #1030, the T086 table in `results/t086_087.md` (lines 1-4), T086's row
  in `tasks.csv`, row F084 in `findings.csv`, and the head of the ZL3b file for its format.
- Not read before the counts are pushed: `scripts/t086_087_line_shape.py`, its imports, T086 logs,
  `results/t785/`.

## What is counted

For Currier A and Currier B pages of ZL3b:

1. paragraphs, one per paragraph-initial word;
2. the share of paragraph-initial words starting with p, t, k or f;
3. the number of other line starts and the share of them starting with p, t, k or f;
4. the number of mid-line words and the share of them starting with p, t, k or f.

## Parse steps (blind pass)

1. Page language is `$L=A` or `$L=B` in the page header. Pages without `$L` are skipped.
2. A text line is a locus line whose type code starts with `P` (P0, P1, Pb, Pc, Pr, Pt and so on).
   Labels, circles and radii are left out. Comment lines (`#`) are skipped.
3. Inline comments `<!...>` are removed first.
4. A line that carries `<%>` starts a paragraph. Its first word is a paragraph-initial word. The first
   word of every other text line is an "other line start".
5. Mid-line words are every word after the first on every text line, the last word included.
6. `[a:b]` takes the first reading.
7. `{...}` keeps its letters and loses the braces. `'` is removed.
8. Words split on `.`, `,` and the drawing breaks `<->` and `<~>`. Other `<...>` tags are removed.
9. Words with `?` or `@nnn;` stay and are counted as written. Empty words are dropped.
10. A word starts with a gallows when its first character is `p`, `t`, `k` or `f`. Benched gallows
    (`cth`, `ckh`, `cph`, `cfh`) start with `c` and do not count.

## Tolerances

T086 has no draw-based value. Every count matches exactly. Every share matches when the recount's
share, formatted to a whole percent (`format(x, '.0%')`), equals the logged one.

## Deciding rows

- paragraphs, A and B (234, 467);
- paragraph-start gallows share, A and B (82%, 87%);
- other line starts, count and share, A and B (1,323 at 8%, 2,000 at 10%);
- mid-line share, A and B (14%, 6%);
- the two ranges in F084 (8-10%, 6-14%);
- the two orderings the call rests on: paragraph starts far above both other groups in A and B, and
  other line starts below mid-line in A.

F084's caveat also quotes 83% and 87% from T785 ("rare-glyph words kept as written"). Those are T785's
numbers, not T086's. They are compared and listed, and do not decide the verdict.

## Decision rule

- supported: every deciding value matches and the call follows;
- refuted: a deciding value fails under the judged reading, with a concrete case;
- undecided: a check cannot run.

The blind pass uses the steps above. After it is committed and pushed, T086's code is read. Where the
report and task row leave a step unstated, the reviewed code's convention is taken, listed in
`unstated.csv` with its effect, and the verdict is judged under it. If the logged values reproduce only
with the loader as it ran when T086 was logged, that loader is judged, and the committed loader's
values are reported beside it.
