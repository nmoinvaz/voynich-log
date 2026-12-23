# T1575 · Independent recount of T811 (#1178)

**Supported.** All 133 deciding comparisons pass ([checks.csv](checks.csv)). 39 of 44 testable rows replicate in FG2a
(89%, bar 80%), 1a, 1b, 3b, 6a and 9c are weaker, and none contradicts. Plan: [plan.md](plan.md).

| Check | What | Result |
|---|---|---|
| D1 | served and native FG2a: 3,190 rows, 194 pages, 636, expectation 367.4, seven counts, map check 2,338 of 2,362 | pass |
| D2, D3 | 44 FG2a values and calls | pass |
| D4 | 39 of 44, the five weaker rows, no contradiction | pass |
| D5 | 34 rows in both GC2a and FG2a, only 1b in neither, GC2a 38 of 42 with 7b contradicting | pass |
| D6 | 38 jobs exit 0; no scored row is untestable or unrun | pass |
| D7 | the frozen scorer returns T646's three files byte for byte | pass |
| D8 | 4a, 11a, 1f, 7b, 9b, 11b and the 98 and 892 label loci | pass |

The other rows of checks.csv also pass, among them CD2a's 66 untagged pages and three failed jobs, 110 of 112
identical files between two runs, and T419b with `PYTHONHASHSEED=0` run twice. Three rows are marked `note` (below).

## How independent this is

- The row table and counts were committed and pushed (494aee75) before any `t811` script or `t742_pairs.py` was
  opened.
- The seven pairs (636, 367.4 and the counts) matched on the first pass. The map check did not: it gave 2,318 of
  2,341. Two parse choices were then changed with the mismatch in view (`<~>` joins words; no `$L` filter), so the
  map check's 2,338 is not a blind match. Both are in plan.md.
- The jobs and scorer are T646's, unedited, as the task asks. The recount is of the served file, the wrapper, the map
  check and the table. It is not a second implementation of the 44 rows.
- Read beyond the brief's list before the counts: `results/t646/plan.md` and README, `results/t742/plan.md` and the
  head of its `pre.json`, and `results/t811/fg/runs.log` (job names, exit codes, times). T811's code was not
  remembered from earlier work.
- T646's jobs import `vx.py`, `t286_near_pen.py` and `t395_slot_columns.py`, which the runner had read for earlier
  recounts. They import no `t811` or `t742` module.
- T1105 (F1185) had already rebuilt T811's served file. It was seen only after the counts were pushed.

## Commands

`RUN1` and `RUN2` are two empty folders outside the repo.

| Command | Exit |
|---|---:|
| `bash scripts/t1575_all.sh RUN1`, and `RUN2` | 0, 0 |
| `python3.14 -I -B scripts/t1575_map.py DL RUN RUN/served`, again on both after the map check fix | 0, 0 |
| `bash scripts/t1575_side.sh RUN1`, and `RUN2` (inside: t434b 0, t611 1, t630 1, as in T811) | 0, 0 |
| `bash scripts/t1575_collect.sh RUN1 RUN2` | 0 |
| `python3.14 -I -B scripts/t1575_checks.py DL` | 0 |

`DL` is `~/Source/voynich-log/dl`. The served file did not change with the map check fix (same sha256), so the jobs
were not rerun.

## The two runs

150 files are byte-identical. `fg/t419b.md` and `fg/t419b.out` differ, in T419b's planted column
([compare.txt](compare.txt)). The `runs.log` files hold job times and are left out. Over hash seeds 0 to 4 the column
spans .39 to .41 in A and .34 to .36 in B; seeds 2 and 3 give identical output. That matches T811's "moves by .01 to .02". The unseeded job runs gave .38 and
.40 in A. No score depends on the column.

Against `results/t811/`, the FG2a job outputs and score files, and `t434b`, `t611` and `t630` on CD2a, are
byte-identical, apart from T419b's.

## Steps the report leaves open

See [unstated.csv](unstated.csv). The two that change a number:

| Step | Effect |
|---|---|
| `<~>` joins words (T742's plan states it, T811's report does not) | map check 2,314 of 2,337 without it |
| the map check ignores the `$L` filter that the count rows use | map check 2,314 of 2,337 with it |

## Text to tighten in T811's files

It changes no number or call.

`results/t811/README.md:27` (also `plan.md:49` and F912): "10c rests on 98 FG2a label loci against ZL's 892". Both
are loci counts, and 892 covers numbered pages only (1,029 with fRos). The row itself scores label words: 34 in
FG2a against 1,072 in ZL (`fg/t409.out`, `results/t646/zl/t409.md`). The interval is wide because of the 34.

## Departures

- Run on the Mac mini with Python 3.14 and numpy 2.5.5, not surface-laptop-4 with Python 3.10.
- The T1575 scripts use the standard library; T646's jobs need numpy.
- The two runs went side by side, two processes at nice 10.
- CD2a: only the three jobs behind F912's "not run" claim were rerun, not its scorer column.
