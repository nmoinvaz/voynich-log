# T1227 · Replay of T771

**Supported.** T771's scripts reproduce every decisive number exactly. In ZL3b B the
offset partner's reuse O/E is 1.282, the index partner's 1.173, the difference
+0.110 [-0.041, +0.263], gates 19 and 20 of 20: neither.

All 26 other files in `results/t771` match. Counts, gates, scores, tables, logs and
`t771.svg` are byte-identical. The six mutant logs match once the script path is
normalized, and the four `done.*` files match by exit code. The nine `done.*` files
committed at fba08726 and later removed match by exit code too.

T771's write-up has five hand-rounding slips. Each rounds an already rounded figure.
The committed JSON holds the same values as the replay, and F863 quotes none of them.

| File | Written | Should read | Exact value |
|---|---:|---:|---:|
| `results/t771/README.md`, planted d | +0.29 | +0.28 | 0.284808 |
| `results/t771/README.md`, O/E at offset on 7,084 units | 1.28 | 1.27 | 1.274687 |
| `results/t771/plan.md`, ZL3b A index, both | 130 | 129 | 129.4817 |
| `results/t771/plan.md`, IT2a B offset, one edit | 260 | 259 | 259.4538 |
| `results/t771/plan.md`, IT2a A index, exact | 26 | 25 | 25.4992 |

![replayed difference](replay/t771.svg)

[Issue 830](https://github.com/nmoinvaz/voynich-log/issues/830). [Plan](plan.md),
committed at 7843208c before any replay output. [Full comparison](compare.md),
[replayed files](replay/).

## Numbers in T771's README, plan and F863

| Where | Number | Quoted | Replay | Result |
|---|---|---|---|---|
| README, F863 | call, ZL3b B | neither | neither | same |
| README, F863 | offset reuse O/E | 1.282 | 1.282 | same |
| README, F863 | index reuse O/E | 1.173 | 1.173 | same |
| README, F863 | difference d | +0.110 | +0.110 | same |
| README, F863 | 95% interval of d | [-0.041, +0.263] | [-0.041, +0.263] | same |
| README, F863 | ZL3b B gates, offset and index | 19 and 20 | 19 and 20 | same |
| README, F863 | IT2a B d | +0.069 | +0.069 | same |
| README | IT2a B interval | [-0.078, +0.204] | [-0.078, +0.204] | same |
| README | IT2a B gates | 20 and 20 | 20 and 20 | same |
| README | ZL3b A gates, offset and index | 14 and 16 | 14 and 16 | same |
| README | IT2a A gates, offset and index | 10 and 13 | 10 and 13 | same |
| README, F863 | both A calls | untestable, untestable | untestable, untestable | same |
| README | planted d, ZL3b B offset plant | +0.29 | +0.28 | rounded twice, exact value 0.284808 |
| README | units with both neighbors | 7,084 | 7,084 | same |
| README, F863 | O/E at offset -1 | 1.22 | 1.22 | same |
| README | O/E at offset | 1.28 | 1.27 | rounded twice, exact value 1.274687 |
| README, F863 | O/E at offset +1 | 1.15 | 1.15 | same |
| README | O/E at index | 1.15 | 1.15 | same |
| README | exact hits, offset | 94 | 94 | same |
| README | exact expected, offset | 68.9 | 68.9 | same |
| README, F863 | exact O/E, offset | 1.365 | 1.365 | same |
| README | exact hits, index | 90 | 90 | same |
| README | exact expected, index | 75.4 | 75.4 | same |
| README | exact O/E, index | 1.194 | 1.194 | same |
| README | exact d | +0.170 | +0.170 | same |
| README | exact interval | [-0.132, +0.483] | [-0.132, +0.483] | same |
| README | near bin units | 2,147 | 2,147 | same |
| README | near bin offset O/E | 1.278 | 1.278 | same |
| README | near bin index O/E | 1.040 | 1.040 | same |
| README, F863 | near bin d | +0.238 | +0.238 | same |
| README, F863 | near bin interval | [+0.039, +0.456] | [+0.039, +0.456] | same |
| README | far bin units | 4,596 | 4,596 | same |
| README | far bin offset O/E | 1.265 | 1.265 | same |
| README | far bin index O/E | 1.237 | 1.237 | same |
| README | IT2a B near bin d | +0.056 | +0.056 | same |
| README, F863 | beside bin rows | 12 | 12 | same |
| plan.md | ZL3b B units | 7989 | 7989 | same |
| plan.md | ZL3b A units | 2523 | 2523 | same |
| plan.md | IT2a B units | 7686 | 7686 | same |
| plan.md | IT2a A units | 2264 | 2264 | same |

## Quoted from other tasks (not rerun)

| Where | Number | Quoted | Their committed result | Result |
|---|---|---|---|---|
| README | T371 exact hits | 186 | 186 | same |
| README, F863 | T371 exact O/E | 1.51 | 1.51 | same |
| F863 | T922 B units that move, IT2a and ZL3b | 15 to 16% | 15 to 16% | same |

## Expected counts in T771's plan.md

| Cell | Partner and kind | plan.md | Replayed count.json | Rounded |
|---|---|---:|---:|---:|
| ZL3b A | idx both | 130 | 129.4817 | 129 |
| IT2a B | off edit | 260 | 259.4538 | 259 |
| IT2a A | idx exact | 26 | 25.4992 | 25 |

3 of 24 entries differ from the rounded value.

## JSON values, leaf by leaf

| File | Values | Equal |
|---|---:|---:|
| count.json | 88 | 88 |
| gate_IT2a.json | 514 | 514 |
| gate_ZL3b.json | 514 | 514 |
| repro.json | 8 | 8 |
| score_IT2a.json | 190 | 190 |
| score_ZL3b.json | 190 | 190 |

## Commands

From the worktree root, one process at a time at nice 10. The full run took 6 s.
Python 3.14.10, NumPy 2.5.5.

| Command | Exit |
|---|---:|
| `cargo build --release` in `solver/` (commit 73d38a1c, not used by these scripts) | 0 |
| `python3.14 -I -B scripts/t1227_time.py` | 0 |
| `bash scripts/t1227_run.sh` | 0 |
| `python3.14 -I -B scripts/t1227_compare.py` | 0 |

Phases inside `t1227_run.sh`:

| Phase | Exit |
|---|---:|
| `fixture` | 0 |
| `fixture --mutate=exactonly` | 1 |
| `fixture --mutate=flip` | 1 |
| `fixture --mutate=noindel` | 1 |
| `fixture --mutate=plantswap` | 1 |
| `fixture --mutate=swap` | 1 |
| `fixture --mutate=thr15` | 1 |
| `repro` | 0 |
| `count` | 0 |
| `gate ZL3b` | 0 |
| `gate IT2a` | 0 |
| `score ZL3b` | 0 |
| `score IT2a` | 0 |
| `report` | 0 |
| graph | 0 |

The six mutants exit 1 as they should: each planted fault stops the fixture.

## Wrappers

* `scripts/t1227_t771_run.sh` is `t771_run.sh` with scripts read from this worktree,
  output in `results/t1227/replay`, and `-I -B` in place of `-P -s -B`.
* `scripts/t1227_t771_graph.py` is `t771_graph.py` with the output folder changed.
* `scripts/t1227_run.sh`, `t1227_time.py` and `t1227_compare.py` are new.

No old script was changed. No replayed file is over 100 kB, so all are committed and
there is no `texts.sha256`. No number here depends on the hash seed or on drift.
