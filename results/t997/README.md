# T997: do our standard-library scripts run faster under PyPy?

**Refuted.** Only 1 of 8 scripts is byte-identical and at least 50% faster under PyPy 3.11. The
rule needs 5, and fewer than 3 refutes.

- `t920_recount` passes: -66.4%.
- `t924_recount` is identical but misses the bar: -47.6%.
- The other six do not load. PyPy 3.11 rejects f-string syntax that needs Python 3.12.

The plan and the step run for each script are in [plan.md](plan.md). CPython is 3.14.10. PyPy is
8.0.1 (Python 3.11.17).

![Median wall time per script under CPython and PyPy](times.svg)

## Unchanged scripts

Median wall time of 3 runs. The change is a percent of CPython time.

| script | step | CPython s | PyPy s | change | identical | cause |
|---|---|---:|---:|---:|---|---|
| `t920_recount` | main run, 10,000 draws | 416.9 | 140.2 | -66.4% | yes | |
| `t924_recount` | one cell, ZL3b-B | 43.0 | 22.6 | -47.6% | yes | |
| `t544_unit_spaces` | verdict texts | 57.9 | fails | | no | 3.12 f-string syntax |
| `t543_own_model` | Italian texts | 55.1 | fails | | no | 3.12 f-string syntax |
| `t535_combined_edge` | full texts | 52.0 | fails | | no | 3.12 f-string syntax |
| `t533_edge_card` | verdict texts | 46.7 | fails | | no | 3.12 f-string syntax |
| `t580_soft_cap_run_on` | verdict texts | 40.0 | fails | | no | 3.12 f-string syntax |
| `t524_one_cipher` | texts and scores | 28.2 | fails | | no | 3.12 f-string syntax |

The bench was rerun once. The identity column is the same.

## With the syntax fixed (outside the verdict)

The six failures come from three imported files: `t286_near_pen.py`, `t289_fuse.py` and
`t467_walk_junction.py`. Copies named `scripts/t997_t*.py` change only the quotes inside the
f-strings. Their syntax trees equal the originals, and their CPython outputs match the unchanged
scripts byte for byte.

| script | CPython s | PyPy s | change | texts identical | `result.json` identical |
|---|---:|---:|---:|---|---|
| `t544_unit_spaces` | 53.8 | 48.7 | -9.5% | yes | no |
| `t543_own_model` | 49.5 | 48.3 | -2.4% | yes | no |
| `t535_combined_edge` | 46.1 | 44.5 | -3.4% | yes | no |
| `t533_edge_card` | 40.8 | 40.9 | +0.3% | yes | no |
| `t580_soft_cap_run_on` | 36.9 | 38.9 | +5.6% | yes | no |
| `t524_one_cipher` | 26.0 | 30.2 | +16.4% | yes | no |

So fixing the syntax would not change the verdict. None of the six is identical or near 50% faster.

### Why `result.json` differs

Most differing values are float rounding under 1e-9 relative. In each script, 10 or 11 values differ
by more. All are in the `t448` page drift measure. The largest gap is between 0.0039 and 0.0037 in
`t524`.

One `t544` text was traced:

| cause | effect |
|---|---|
| `t156_161.js()` sums over an unsorted set | PyPy keeps insertion order, CPython hash order. Sorting the keys closes most of the gap. |
| `math.log2` differs in the last bit | 2,197 of 19,999 test inputs differ. Near-tied distances then rank differently in the drift correlation. |
| `sum()` of floats | `sum([0.1] * 10)` is 1.0 on CPython 3.14 and 0.9999999999999999 on PyPy 3.11. |

The other five differ in the same fields. They were not traced one by one.

## Profiles of the three slowest

cProfile under CPython 3.14, on the same steps. Profiling inflates the times. The module, `exec` and
step entry points are left out.

### `t920_recount`

| function | cumulative s | own s | calls |
|---|---:|---:|---:|
| `run_reading` | 704.1 | 44.5 | 2 |
| `stat` | 397.5 | 142.4 | 20,002 |
| `random.shuffle` | 262.0 | 68.2 | 69,050,000 |
| `is_near` | 255.1 | 62.3 | 595,329,670 |
| `dict.get` | 191.1 | 191.1 | 595,329,747 |

**Fix:** replace the one large pair cache with a set of near words for each word type. The test
`a == b or is_near(a, b)` becomes `b in near[a]`.

### `t544_unit_spaces`

| function | cumulative s | own s | calls |
|---|---:|---:|---:|
| `t544_unit_spaces.write` | 59.4 | 0.0 | 10 |
| `t504_deck_fusion.measure` | 44.3 | 0.0 | 12 |
| `t489_fusion.measures` | 44.0 | 0.0 | 12 |
| `t544_unit_spaces.score` | 43.9 | 0.0 | 10 |
| `t544_unit_spaces.measure` | 43.9 | 0.0 | 10 |

**Fix:** these five only call other functions. Below them, the habit word choice measures the edit
distance to every recent word. Skip a recent word when the length difference alone shows it cannot
beat the best so far.

### `t543_own_model`

| function | cumulative s | own s | calls |
|---|---:|---:|---:|
| `t536_other_plaintexts.score_job` | 55.6 | 0.0 | 10 |
| `t533_edge_card.measure` | 51.2 | 0.0 | 12 |
| `t504_deck_fusion.measure` | 47.3 | 0.0 | 12 |
| `t489_fusion.measures` | 47.0 | 0.0 | 12 |
| `t536_other_plaintexts.read_job` | 43.1 | 0.0 | 10 |

**Fix:** the same skip in the habit word choice.

### Fixes, measured

Each fix is patched in at run time by `scripts/t997_fix.py FIX SCRIPT ARGS`. Fixed and unchanged
runs alternated, 3 each. Every output matched the unchanged run byte for byte. No old script was
edited.

| script | fix | unchanged s | fixed s | change |
|---|---|---:|---:|---:|
| `t920_recount`, 1,000 draws | near sets (`near_sets`) | 32.5 | 19.7 | -39.4% |
| `t544_unit_spaces` | length skip (`nearest`) | 50.2 | 45.2 | -10.0% |
| `t543_own_model` | length skip (`nearest`) | 44.5 | 38.2 | -14.2% |

One full 10,000-draw run with near sets took 208.4 s. Its three CSVs match the unchanged run.

Two other fixes looked good in the profile and were not worth it:

| script | tried | change |
|---|---|---:|
| `t920_recount` | `random.shuffle` written out (`shuffle`) | -1.8% |
| `t544_unit_spaces` | faster one-edit test (`one_off`) | -0.4% |

## Limits

- The machine was shared, with a load average of 9 to 18.
- The issue asked for `-I -B`. `-I` ignores `PYTHONHASHSEED`, so the runs used `-s -P -B`.
- A generator step covers only part of its task's work.
- The eight were ranked by script file. `t414_*.py` (T972) and `t335_left_to_right.py` (T973) run
  directly for over 150 s. A ranking by task could put them in place of some of the last four.

## Files

| file | content |
|---|---|
| `times.csv`, `same.csv` | every timed run and every file comparison |
| `rerun_times.csv`, `rerun_same.csv` | the single rerun |
| `table.csv`, `times.svg` | built by `scripts/t997_table.py results/t997` |
| `profile.csv` | the profile rows |
| `fixes.csv` | the fix timings |
