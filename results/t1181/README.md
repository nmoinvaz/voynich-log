# T1181: replay of T758

**supported.** `gate.md`, `tables.md` and the `reproduce` output are byte-identical
to T758's. Every number in T758's files and in F849 matches. No text slip found.

Full replay, no subset ([plan](plan.md)), one process, on macbook-air-m5.

## Compared numbers

| Number | Logged | Replayed | Match |
|---|---|---|---|
| `gate.md`: margins, 120 planted copies, gate (whole file) | file | file | yes |
| `tables.md`: estimates, ladder, shares, contributions, gaps (whole file) | file | file | yes |
| T749 odds, ZL (95%) | 4.59 (3.64–5.96) | 4.59 (3.64–5.96) | yes |
| T749 odds, GC2a (95%) | 6.50 (5.31–8.22) | 6.50 (5.31–8.22) | yes |
| (a) odds, ZL | 5.00 (4.11–5.97) | 5.00 (4.11–5.97) | yes |
| (a) odds, GC2a | 6.05 (5.21–7.06) | 6.05 (5.21–7.06) | yes |
| (b) odds, ZL | 1.85 (1.47–2.40) | 1.85 (1.47–2.40) | yes |
| (b) odds, GC2a | 2.30 (1.88–2.86) | 2.30 (1.88–2.86) | yes |
| (c) odds, ZL | 1.89 (1.48–2.42) | 1.89 (1.48–2.42) | yes |
| (c) odds, GC2a | 2.23 (1.85–2.75) | 2.23 (1.85–2.75) | yes |
| Length share of the log drop, ZL / GC2a | 110% / 93% | 109.5% / 93.1% | yes |
| Planted detections (a), ZL / GC2a | 20 / 20 | 20 / 20 | yes |
| Planted detections (b) | 20 / 19 | 20 / 19 | yes |
| Planted detections (c) | 19 / 20 | 19 / 20 | yes |
| Detections required of 20 | 16 | 16 | yes |
| Common comparable, (a) ZL / GC2a | 1,121 / 1,926 | 1,121 / 1,926 | yes |
| Common comparable, (b) ZL / GC2a | 882 / 1,533 | 882 / 1,533 | yes |
| Never comparable, (a) ZL / GC2a | 12,826 / 14,051 | 12,826 / 14,051 | yes |
| Never comparable, (b) ZL / GC2a | 1,620 / 2,210 | 1,620 / 2,210 | yes |
| F849 never comparable, (a) then (b) | 12.8k, 14.1k; 1.6k, 2.2k | same, rounded | yes |
| Common gaps in all, ZL / GC2a | 1,124 / 1,929 | 1,124 / 1,929 | yes |
| Never gaps in all, ZL / GC2a | 27,084 / 27,765 | 27,084 / 27,765 | yes |
| T756 intervals quoted in the README | 1.49–2.37, 1.87–2.86 | T756 tables reproduced | yes |
| Decision | length explains part | length explains part | yes |
| `t758.svg`: eight plotted odds, axis, labels | text | same text | yes |

F849's "plan and gates committed at f3a7a48c and 5167b101" also holds: both
commits exist, dated before the results commit 9469f32f.

## Files that are not byte-identical

| File | What differs |
|---|---|
| `t758.svg` | Only the footnote's host: "Apple M5 Pro, 48 GB, macOS 27.2.1" became "Apple M5, 32 GB, macOS 27.0.1". |
| `mutate_order.log`, `mutate_edge.log`, `mutate_seed.log` | Traceback paths (worktree, and home written as `~`). The line numbers of two frames in `t758_odds.py`: 232 became 239 and 218 became 225. |

Each mutation stops at the same check, on the same source line of the fixture
(71, 74 and 82), with the same message. The shifted frames are below the
fixture, so T758's logs likely predate a seven-line addition to the script,
such as the table marked "added after the result". The history holds one commit
for both, so this is inferred.

## Commands

From the worktree root, with the three BLAS thread variables set to 1.
`R=results/t1181/replay`.

| Command | Exit | Seconds |
|---|---:|---:|
| `scripts/t758_run.sh reproduce` | 0 | 16 |
| `scripts/t758_run.sh gate > $R/gate.md` | 0 | 9 |
| `scripts/t758_run.sh score > $R/tables.md` | 0 | 12 |
| `scripts/t758_run.sh gate --mutate=order` | 1 (expected) | 1 |
| `scripts/t758_run.sh gate --mutate=edge` | 1 (expected) | 0 |
| `scripts/t758_run.sh gate --mutate=seed` | 1 (expected) | 1 |
| `python3 -s -B scripts/t1181_t758_graph.py` | 0 | 0 |

`t758_run.sh` runs each script at `nice -n 10`. The one patched copy,
`scripts/t1181_t758_graph.py`, changes the output folder line only.
