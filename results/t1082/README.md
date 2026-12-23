# T1082: replay of T551

**supported.** T551's committed scripts, rerun unchanged on their own seeds, reproduce every number in
`results/t551/` and finding F628. T551's own verdict stays refuted.

Full replay, no subset: the h .4 control and 25 texts. Python 3.14.10 on an Apple M5 Pro, macOS 27.2.1.
origin/main at 71f26db6, research checkout at 816e49d8. The three scripts took 63 s wall with two workers.
Plan: plan.md.

## One difference, not a number

`t551.svg` differs in one line, the host footnote: the logged graph says "Apple M5, 32 GB, macOS 27.0.1", the
replayed one "Apple M5 Pro, 48 GB, macOS 27.2.1". Every plotted point and label is the same.

## Compared

The Reading section of `t551.md` is fixed text inside `t551_report.py`, so a matching `t551.md` does not check
it. Its numbers and F628's are recomputed from the replayed `t551.json`. The T545 and T535 numbers they quote
come from those tasks' committed JSON, which this task did not replay.

| Number | Logged | Replayed | Match |
|---|---|---|---|
| t551.json values differing | 0 of 668 | 0 of 668 | yes |
| t551.md | committed | committed | yes |
| controls.md | committed | committed | yes |
| t551.svg lines differing beyond the host line | 0 | 0 | yes |
| t551.log lines, order aside | 99 lines, sha256 99cf89c27698 | 99 lines, sha256 99cf89c27698 | yes |
| text and layout files on main | 4 files | 4 files | yes |
| text and layout files at acc3afc | 50 files | 50 files | yes |
| set of text file names at acc3afc | 50 | 50 | yes |
| F628 verdict | refuted | refuted | yes |
| F628 chosen h | 0.3 | 0.3 | yes |
| F628 types per 10k, Latin / Italian / Voynich | 3,195 / 3,104 / 2,966 | 3,195 / 3,104 / 2,966 | yes |
| F628 types in band, verdict seeds | 10/10 | 10/10 | yes |
| F628 edge / R missed, seeds of 10 | 1 / 1 | 1 / 1 | yes |
| F628 Italian near median / Voynich | +33.2% / +24.9% | +33.2% / +24.9% | yes |
| F628 near in band, Latin / Italian | 4/5 / 0/5 | 4/5 / 0/5 | yes |
| F628 median misses, Latin / Italian | 2 / 2 | 2 / 2 | yes |
| F628 halves missed | 9/10 | 9/10 | yes |
| F628 split share, medians / Voynich | 16-18% vs 33.2% | 16-18% vs 33.2% | yes |
| F628 A fit h .1-.4, near | -1.1% / +17.6% / +23.2% / +43.8% | -1.1% / +17.6% / +23.2% / +43.8% | yes |
| F628 A fit h .1-.4, types | 3,023 / 3,157 / 3,257 / 3,364 | 3,023 / 3,157 / 3,257 / 3,364 | yes |
| F628 misses per seed 720-724, Latin | 1,2,3,1,3 | 1,2,3,1,3 | yes |
| F628 misses per seed 720-724, Italian | 2,3,3,2,2 | 2,3,3,2,2 | yes |
| F628 lowest reader | >= 99.25% | >= 99.25% | yes |
| F628 h .4 = T535 A seed 610 (lines, layout) | [True, True] | [True, True] | yes |
| F628 planted h .25 recovered | 0.2 | 0.2 | yes |
| F628 Latin seed 720 misses | ['reset'] | ['reset'] | yes |
| F628 T545 types / edge / R missed, of 10 (committed t545.json) | 10 / 7 / 7 | 10 / 7 / 7 | yes |
| Reading: T545 median misses, Latin / Italian | 4 / 4 | 4 / 4 | yes |
| Reading: T535 A arm halves missed (committed t535.json) | 4/5 | 4/5 | yes |
| Reading: Latin near median | +20.2% | +20.2% | yes |
| Reading: split share medians, Latin / Italian | 16.2% / 18.0% | 16.2% / 18.0% | yes |
| Reading: h .4 near range over fit seeds | +25% to +45% | +25% to +45% | yes |
| F628 run-together rate, T551 | 0.08 | 0.08 | yes |

`numbers.csv` holds the same table.

## Commands

From the worktree root. `scripts/t1082_run.sh` holds the full arguments and `PYTHONHASHSEED=0`.

| Command | Exit |
|---|---:|
| `cargo build --release` in `solver/` (solver commit 73d38a1c, not called by this replay) | 0 |
| `python3.14 -P -s -B scripts/t1082_time.py ...` (one timed step, before the plan) | 0 |
| `scripts/t1082_run.sh WORK` | 0 |
| ... `nice -n 10 python3.14 -P -s -B scripts/t551_a_same_deck.py` | 0 |
| ... `nice -n 10 python3.14 -P -s -B scripts/t551_report.py` | 0 |
| ... `nice -n 10 python3.14 -P -s -B scripts/t551_graph.py` | 0 |
| `python3.14 -I -B scripts/t1082_compare.py > results/t1082/compare.txt` | 0 |

No old script was patched or wrapped. `-I` was not used for them: it ignores `PYTHONHASHSEED`, which T551's
script asserts.

Added scripts: `scripts/t1082_time.py`, `t1082_run.sh`, `t1082_compare.py`.
