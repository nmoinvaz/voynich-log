# T1055: does T503 reproduce on a replay of its own scripts?

**Verdict: supported.** Every output of T503's scripts reproduces byte for byte, except the graph's host footnote.
Every number in F570 reproduces.

The replay was full, with no subset. It took 61 s on T503's own 2-worker pool at nice 10. No old script was changed
or patched.

## Files in `results/t503/`

`plan.md` is an input and is not compared. `t503.md` ends with a hand-written "Reading" section that no script writes.
Its numbers that also stand in F570 are in the second table. The rest were read against the replayed report and
`quires.md`, and agree.

| File | Numbers compared | Result |
|---|---:|---|
| `common_r020_A.lines.jsonl` | 1,722 lines of text | byte-identical |
| `common_r020_A_seed456.lines.jsonl` | 1,712 lines of text | byte-identical |
| `common_r020_A_seed457.lines.jsonl` | 1,710 lines of text | byte-identical |
| `common_r020_A_seed458.lines.jsonl` | 1,716 lines of text | byte-identical |
| `common_r020_A_seed459.lines.jsonl` | 1,701 lines of text | byte-identical |
| `common_r020_B.lines.jsonl` | 2,645 lines of text | byte-identical |
| `common_r020_B_seed456.lines.jsonl` | 2,641 lines of text | byte-identical |
| `common_r020_B_seed457.lines.jsonl` | 2,659 lines of text | byte-identical |
| `common_r020_B_seed458.lines.jsonl` | 2,656 lines of text | byte-identical |
| `common_r020_B_seed459.lines.jsonl` | 2,656 lines of text | byte-identical |
| `drift_miss_r.svg` | 796 | only the host footnote differs (line 130) |
| `quires.md` | 31 | byte-identical |
| `t503.json` | 892 | byte-identical |
| `t503.log` | 729 | byte-identical |
| `t503.md` | 487 | generated part byte-identical; the old file adds a hand-written section after it |

## Findings row F570

| F570 quantity | Ledger | Replay |
|---|---|---|
| chosen r | 0.2 | 0.2 |
| A drift rho / Voynich A | +.321 / +.267 | +0.321 / +0.267 |
| B drift rho, held out / Voynich B | +.216 / +.255 | +0.216 / +0.255 |
| seeds matching drift, A and B | all | 5 of 5, 5 of 5 |
| types per 10k, r .2 A / B | 2,621 / 2,567 | 2,621 / 2,567 |
| types per 10k, Voynich A / B | 2,966 / 2,307 | 2,966 / 2,307 |
| traits missed of 12, A / B | 3 / 1 | 3 / 1 |
| singletons A, model / Voynich | .540 / .688 | 0.540 / 0.688 |
| singletons B, model / Voynich | .393 / .679 | 0.393 / 0.679 |
| edge excess A / B (bits) | .173 / .227 | 0.173 / 0.227 |
| h2 A / B (bits) | 2.439 / 2.238 | 2.439 / 2.238 |
| A traits missed in at least 3 seeds | near-repeats, word-pair MI (also R_last in t503.md) | Rlast, near, wordmi |
| B traits missed in at least 3 seeds | near-repeats | near |
| last A sheet parts / first sheet | 7/18/32 of 11/39/72 | 7 / 18 / 32 of 11 / 39 / 72 |
| types per first 1,000 tokens of a quire, T503 | ~590 to 487 | 590 to 487 |
| Timm misses A / B | 7 / 4 | 7 / 4 |
| r = 0 = T467 and weights off = T498, byte-identical | yes | 6 of 6; 10 of 10 |
| progressive control | passes | passes |
| B seeds 455 / 457 misses | [near] / [wordmi, near] | [near] / [wordmi, near] |
| r .1 and r .4 median misses on A | 3 / 3 | 3 / 3 |
| lowest B seed drift rho | +.103 | +0.103 |
| verdict | favored | favored |

## Commands

`sh scripts/t1055_run.sh <worktree>` runs the replay from `~/Source/voynich-research` (at 816e49d), with
`D=~/Source/voynich-log/dl`, `T=$TMPDIR/t1055work`, `OUT=results/t1055/replay` and
`py=env -u PYTHONPATH PYTHONHASHSEED=0 nice -n 10 python3.14 -P -s -B` (Python 3.14.10).

| Command | Exit |
|---|---:|
| `$py scripts/t1055_time.py . $D/bible $T $D` (before the plan) | 0 |
| `$py scripts/t503_sheet_common.py . $D/bible $T $D $OUT/t503 > $OUT/t503/t503.log 2>&1` | 0 |
| `$py scripts/t503_quires.py . $D/bible $T $D $OUT/t503 > $OUT/t503/quires.md` | 0 |
| `$py scripts/t503_graph.py $OUT > $OUT/graph_table.md` | 0 |
| `$py scripts/t1055_compare.py . $D/bible $T $D` | 0 |

## Departures from the runner's usual setup

- `-P -s -B` instead of `-I -B`. `-I` ignores `PYTHONHASHSEED`, and T503 asserts it is 0.
- The wrapper linked `$OUT/t467` and `$OUT/t498` to the committed `results/` folders, which T503 only reads. The links
  are not committed.
- `scripts/data_graphs.py` has changed since T503. The change does not touch anything this graph draws: the only
  differing line is the footnote naming the host (Apple M5, 32 GB, macOS 27.0.1 then; Apple M5 Pro, 48 GB, macOS
  27.2.1 now).
