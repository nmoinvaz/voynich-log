supported

# T1119: replay of T709

T709's scripts reproduce its results. tables.md (sha256 675d704d...9650050) and t709.svg
(b22d99df...862ae5b99) are byte-identical to the committed copies. All five deliberate errors
exit nonzero. One upper bound in findings row F797 is off by .001 through rounding twice; no
decision depends on it. The finding stays exploratory: a replay does not test its interaction
claim or give independent evidence.

## Compared numbers

Values are A GC2a-ZL unless stated. "Logged" is F797 and results/t709/README.md.

| Number | Logged | Replayed | Match |
|---|---|---|---|
| Agreeing lines, A | +.011 (-.009 to +.032) | +.010802 (-.009009 to +.031453) | upper bound no, see below |
| Differing lines, A | +.040 (+.021 to +.079) | +.040294 (+.021241 to +.078707) | yes |
| Differing lines, A, IT2a-ZL | -.018 (-.043 to +.016) | -.018044 (-.042522 to +.015983) | yes |
| Agreeing lines, B | +.003 (-.003 to +.009) | +.003132 (-.003245 to +.009274) | yes |
| Differing lines, B | +.024 (+.016 to +.035) | +.024097 (+.015674 to +.035419) | yes |
| B ZL to GC splits / merges | 693 / 62 | 693 / 62 | yes |
| README: four-row paired table, 8 intervals | see results/t709/README.md | same at 4 decimals | yes |
| README: line counts, A (agree, differ, missing, both moves) | 850, 707, 0, 158, 31 | same | yes |
| README: line counts, B | 1110, 1356, 1, 145, 39 | same | yes |
| README: boundary table (lines, splits, merges, complex), 4 rows | see results/t709/README.md | same | yes |
| README: most frequent final glyph of split parts | o (A), l (B); y second part | same | yes |
| T646 two-reader split, 8 ratios and 2,252 / 1,867 lines | asserted by the script | passed; A GC2a .048 / .099 | yes |
| results/t709/tables.md, every value | committed file | byte-identical | yes |
| results/t709/t709.svg | committed file | byte-identical | yes |
| Decision in A | spacing-dependent | spacing-dependent | yes |

## Disagreement with the text

F797 gives the A agreeing-lines upper bound as +.032. results/t709/tables.md:48 and the replay
(results/t1119/replay/tables.md:48) give +0.031453, which rounds to +.031. results/t709/README.md
prints +.0315, and rounding that again gives +.032. The interval includes zero either way.

## Commands and exit codes

From the worktree root: `bash scripts/t1119_run.sh` (exit 0). It runs, with one BLAS thread and
nice -n 10, through `uv run -q --no-project --with numpy python -I -B`:

| Command | Exit |
|---|---|
| scripts/t709_spaces.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl | 0 |
| same, --mutate=weights (repeated-page calculation failed) | 1 |
| same, --mutate=position (position fixture failed) | 1 |
| same, --mutate=boundary (boundary fixture failed) | 1 |
| same, --mutate=decision (decision fixture failed) | 1 |
| same, --mutate=prior (T646 split mismatch) | 1 |
| scripts/t1119_t709_graph.py | 0 |

Before the plan, `--controls` was run once to time a step (exit 0, 173 s wall, 34 s CPU).

## Changes

- scripts/t709_spaces.py and t709_boot.py ran unchanged. No worker limit was needed.
- scripts/t1119_t709_graph.py: copy of t709_graph.py with the input and output folder moved from
  results/t709 to results/t1119/replay.
- scripts/t1119_run.sh: runs the commands above.

No solver and no file over 100 kB. NumPy came from uv rather than the venv named in T709's README.
