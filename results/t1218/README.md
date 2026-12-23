# T1218 · Supported: T751 reproduces exactly

[Plan](plan.md) · [Comparison](tables.md) · [Replayed graph](replay/t751.svg)

**Supported.** T751's scripts, rerun on the current data, give the same numbers as T751 and F841. The full replay ran, with no subset.

| Files in `results/t751/` | Count | Result |
|---|---:|---|
| JSON, `gate.md`, `tables.md`, `t751.svg`, `fixture.log`, phase logs | 26 | byte-identical |
| `done.*.txt` | 6 | same exit code, time of day differs |
| Mutation logs | 5 | same failed check, traceback differs |

All 36 numbers compared from F841 and T751's README match.

The mutation logs print the script folder path. Their `<module>` frame also says line 200, against 279 in the replay. T751 wrote them with the plan-commit script (bce13b3a, where the call is on line 200) and added the score, post and report phases afterwards. The failed check and its message are the same.

The graph is byte-identical to T751's, so no new one was drawn.

## Commands and exit codes

`scripts/t1218_replay.sh` ran every phase in one process at `nice -n 10`, in 12 s. The exact command line per phase is in [plan.md](plan.md).

| Command | Exit |
|---|---:|
| `t1218_run.sh fixture` | 0 |
| `t1218_run.sh fixture --mutate=join` | 1 |
| `t1218_run.sh fixture --mutate=edge` | 1 |
| `t1218_run.sh fixture --mutate=rank` | 1 |
| `t1218_run.sh fixture --mutate=line` | 1 |
| `t1218_run.sh fixture --mutate=tail` | 1 |
| `t1218_run.sh gate 0` | 0 |
| `t1218_run.sh gate 1` | 0 |
| `t1218_run.sh gate 2` | 0 |
| `t1218_run.sh gate 3` | 0 |
| `t1218_run.sh gate_report` | 0 |
| `t1218_run.sh score All` | 0 |
| `t1218_run.sh score A` | 0 |
| `t1218_run.sh score B` | 0 |
| `t1218_run.sh post All` | 0 |
| `t1218_run.sh post A` | 0 |
| `t1218_run.sh post B` | 0 |
| `t1218_run.sh report` | 0 |
| `t1218_graph.py` | 0 |
| `python3.14 -I -B scripts/t1218_compare.py` | 0 |

The five mutation runs exit 1 by design, as in T751: each stops at its check.

## Compared numbers

| Number | T751 | Replay | Source | Match |
|---|---|---|---|---|
| Planted copies detected of 20 | 15 | 15 | F841 | yes |
| Matched lines | 2,069 | 2,069 | F841 | yes |
| ZL gaps | 14,574 | 14,574 | F841 | yes |
| IT2a joins | 467 | 467 | F841 | yes |
| Class pairs | 46 | 46 | F841 | yes |
| IT2a vs ZL doubtful, Spearman | +0.889 | +0.889 | F841 | yes |
| Its null mean | +0.520 | +0.520 | F841 | yes |
| Its upper-p | 0.0001 | 0.0001 | F841 | yes |
| IT2a vs GC2a doubtful, Spearman | +0.878 | +0.878 | F841 | yes |
| Its null mean | +0.463 | +0.463 | README | yes |
| vs ZL all lines, Spearman | +0.865 | +0.865 | README | yes |
| Its null mean | +0.501 | +0.501 | README | yes |
| Inner-cut rate, Spearman | -0.496 | -0.496 | README | yes |
| Its null mean | +0.051 | +0.051 | README | yes |
| Its upper-p | 0.998 | 0.998 | README | yes |
| Inner-cut class pairs | 26 | 26 | README | yes |
| IT2a inner cuts | 209 | 209 | README | yes |
| Inner positions | 58,796 | 58,796 | README | yes |
| ZL vs GC2a, Spearman | +0.930 | +0.930 | README | yes |
| Section A, Spearman | +0.912 | +0.912 | README | yes |
| Section B, Spearman | +0.850 | +0.850 | README | yes |
| Section A, upper-p | 0.0001 | 0.0001 | README | yes |
| Section B, upper-p | 0.0001 | 0.0001 | README | yes |
| Comma gaps joined / all | 416 / 1163 | 416 / 1163 | README | yes |
| Comma gaps joined, % | 36 | 36 | README | yes |
| Period gaps joined / all | 51 / 13411 | 51 / 13411 | README | yes |
| Period gaps joined, % | 0.4 | 0.4 | README | yes |
| Period-gap pairs, All | 42 | 42 | README | yes |
| Period-gap Spearman, All | +0.686 | +0.686 | F841 | yes |
| Its null mean | +0.130 | +0.130 | F841 | yes |
| Its upper-p | 0.0001 | 0.0001 | README | yes |
| Period-gap Spearman, B | +0.664 | +0.664 | README | yes |
| Its null mean | -0.031 | -0.031 | README | yes |
| Period-gap Spearman, A | +0.346 | +0.346 | README | yes |
| Its upper-p | 0.074 | 0.074 | README | yes |
| Lowest to highest join rate, % | 0 to 44 | 0 to 44 | README | yes |

36 numbers, 0 differ.
