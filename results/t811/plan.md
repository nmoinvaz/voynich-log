# T811 · Do the structure items hold in FG2a with the scorer frozen? (#414)

Written before any FG2a or CD2a item is scored. Manuscript statistics only. No decoding.

## Hypothesis

The structure items hold in FG2a, Friedman's First Study Group transcription, as they did in GC2a (F790: 38 of 42
testable rows). F790's scorer was changed twice after GC2a's output was seen. Nobody has seen these items' output on
FG2a, and the scorer is now fixed.

## Rule (from the issue, fixed)

- Jobs: `scripts/t646_run.py`'s, unedited. Scorer: `scripts/t646_score.py`, unedited. Both as on main.
- **Replicated** if at least 80% of testable rows replicate and none contradicts. Else **not replicated**.
- Testable rows are the scorer's `replicates`, `weaker` and `contradicts`. `not testable` and covered rows are outside
  the share.
- Every row is reported with its ZL, GC2a and FG2a values side by side.
- CD2a is reported beside them and gets no call. It lacks 66 language tags (F883).

## What is served

`scripts/t811_run.py` swaps one function of T646's runner: the file written in ZL's place. FG2a is mapped to EVA with
`scripts/t742_pairs.py`'s table (T442b's pooled FG table), with `DZ HZ PZ FZ` as one unit each. An unmapped unit
becomes `?`, so loaders drop the word, as they did for GC2a. Gap flags follow T646: a paragraph locus with a drawing
gap in ZL or IT2a gets a bare `<->`, which flags the line and splits nothing. The jobs are told they read `GC`, so
T646's handling of a non-ZL reading applies (T630 takes ZL's logged counts, T636 skips ZL's baseline check). Output
columns headed `GC` in the scorer's own files therefore hold FG2a.

## Controls, in order

1. **Map check** (`scripts/t811_mapcheck.py`), committed before any item is scored. The served FG2a file, read with
   T742's rule (a line's opener is its first mapped first unit), must give T742's FG2a values exactly: seven-pair rows,
   pages, total, expectation and per-pair counts; aligned lines, agreement with ZL and the confusion table; paragraph
   lines and openers per class. If any differs, stop and report. No item is scored.
2. **ZL values.** `results/t646/zl/` is reused. No item script or shared module changed since it was made, and the
   scorer must return the stored `scores.json` from the stored folders.
3. **Each job's own controls** run on FG2a's lines. A required control that fails makes its row `not testable`, as the
   scorer has it.

## What FG2a can and cannot express

| Property | FG2a | Effect |
|---|---|---|
| drawing gaps | not marked | gap-position claims are untestable, the list T646 set aside (items 4 and 8) |
| paragraph marks | editor's (F520) | as for every IVTFF file |
| glyphs | every EVA glyph the rows use has a unit; `g` and `x` have none | 10c loses labels with `g`, as in GC |
| `iin` / `in` / `n` | units `M` (.74 `iin`, .22 `in`), `N`, `L` | 1d, 1g, 1h run on a coarser `i` count |
| uncertain spaces | 4 marked, against 2,460 in ZL | spaces are the reader's firm choices; bears on 4e, 7b, 11d |
| labels | 98 loci, against 892 in ZL | 10c has little to work with |

The script's own result decides each row. This table only says in advance where a miss could be the reader's.

## Abstention

Map check fails: report it, score nothing. A job that exits nonzero or a row the scorer cannot read is `not run` and is
reported, not counted as a miss or a hit. Anything looked at after the scores is labeled exploratory.

## Falsifier

A row that turns to the other side at p < .05 in FG2a, or under 80% of testable rows replicating. The competing
explanation is that an item comes from how EVA's readers cut and spaced the glyphs. The FSG alphabet was made before
EVA, so it can go either way. FG2a sides with IT2a where ZL and IT2a differ (F520), so it is not a wholly unrelated
reading.

## Runs

At most 2 processes, `nice -n 10`, one BLAS thread each. A full FG2a rerun must give the scorer's files byte for byte.
T419b's control plant depends on Python's hash seed (T646), so its printed plant row may differ between runs.
