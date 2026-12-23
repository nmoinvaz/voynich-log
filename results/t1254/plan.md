# T1254 plan: replay of T494

Written before any replay run. Rule: issue #857 (replay; F793).

## Scripts and data

- T494's own `scripts/t494_split_tolerance.py` and the modules it imports, unchanged on origin/main f756895f. None of the
  72 imported modules changed since T494's results commit (6838f934).
- REPO = `~/Source/voynich-research` (816e49d, the `.` of T494's `run.sh`), BIBLES = `~/Source/voynich-log/dl/bible`,
  DL = `~/Source/voynich-log/dl`, WORK = `scripts` (unused by these phases).
- Python 3.14.10, numpy 2.5.5. No script calls the solver, so none is built. `git log -1 -- solver` is 73d38a1c.
- No script is patched. Paths are command-line arguments, and the worker count (2) is one too.
- `results/t1254/t472` is a relative link to `results/t472`: the report reads `OUTDIR/../t472/control.jsonl`.
- No drift statistic is computed by T494, so hash-seed drift does not apply.

## Run time

One grid cell (20 draws of 200 shuffles) takes 17.9 s on this Mac (`scripts/t1254_time.py`, three runs, load 7 to 9 on
18 cores). The full replay is 312 grid cells plus control and part B:

| Step | Jobs | Estimate, one process (s) |
|---|---:|---:|
| control (1 draw each) | 192 | 172 |
| measure | 220 | 100 |
| grid k = 0 | 24 | 431 |
| grid count, shift, mix at k > 0 | 288 | 5,180 |
| full replay | | 5,880 (98 min) |

That is over 1 hour, so this subset is declared. It is about 3,300 s (55 min) of one process, about 30 min with two.

## Declared subset

| Part | Cells | Draws |
|---|---|---|
| control, measure, grid k = 0 | all | all |
| mix | all 96 (every level and k) | 20 |
| count, paragraph restart | k = 2, 5, 10 (24) | 20 |
| count, page restart | k = 2, 5 (16) | 20 |
| every other grid cell (152): count line, count paragraph k = 20, count page k = 10 and 20, shift | all | draw 0 only |

The fully replayed cells are those that fix the tolerance k* of the mix at all three levels, and of count errors at
paragraph and page restart. k* for count at line restart and for shift at all levels is **not** replayed: only their draw 0.

## Commands

`scripts/t1254_run.sh`, from the worktree root. It runs, in this order, at `nice -n 10` with 2 workers, each as
`uv run -q --no-project --with numpy python -I -B -u SCRIPT REPO BIBLES scripts DL results/t1254/replay 2 ...`:

    t494_split_tolerance.py ... control
    t494_split_tolerance.py ... measure
    t494_split_tolerance.py ... grid none
    t1254_subset.py ... full  {count,shift,mix} {A,B}
    t1254_subset.py ... draw0 {count,shift,mix} {A,B}

Then `scripts/t1254_compare.py`, which compares and runs T494's report on merged rows (below).

## Comparisons

Decisive:

- `control.jsonl`, `measure.jsonl`, `measure_poured.jsonl`, `grid_none.jsonl`: byte-identical to `results/t494/`.
- Every fully replayed grid row: the same bytes as the row for that cell in `results/t494/grid_*.jsonl`.
- Every draw-0 row: its draw equals draw 0 of the old row (zG, zL, k_real, word_pct, det).
- From the replayed rows alone, through T494's own functions: the control counts, the segmenter error table, seed
  disagreement, and k* with first failing k for mix (3 levels) and count (paragraph, page).

Secondary: T494's `report` phase over a scratch folder holding the replayed rows, with old rows for the cells replayed
only at draw 0. `t494.md` and the graph should be byte-identical. This checks the report code, not the unreplayed cells.

Files over 100 kB are not committed; `results/t1254/replay/texts.sha256` lists their hashes.

## Verdict rule

supported: every decisive comparison above holds. refuted: any differs. undecided: a script cannot run.
