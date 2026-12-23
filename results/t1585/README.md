# T1585 · Recount of T816's batch-to-batch spread

[Issue 1188](https://github.com/nmoinvaz/voynich-log/issues/1188) · [Plan](plan.md) ·
[Checks](checks.csv) · [Unstated steps](unstated.csv)

**Supported.** All 49 deciding checks pass, 47 of them exactly. The other two are F909's rounded
"about 107 to 121" (recount 107.35 and 120.72). T816's call follows: both V0 B readings are
draw-dependent.

![Batch bars against the 1,000-draw bar](spread.svg)

| B layout | X | Original bar | Long bar | Bootstrap 90% | Wins of 25 |
|---|---:|---:|---:|---:|---:|
| ZL V0 | 120 | 114.50 | 116.05 | 116-118 | 23 |
| ZL V1 | 122 | 129.35 | 116.00 | 115-117 | 25 |
| ZL V2 | 120 | 110.20 | 115.00 | 114-117 | 23 |
| ZL V3 | 120 | 111.70 | 114.00 | 113-116 | 23 |
| ZL V4 | 122 | 114.25 | 117.00 | 115-118 | 22 |
| IT V0, V1 | 112 | 109.20 | 110.00 | 109-111 | 19 |
| IT V2-V4 | 112 | 105.25 | 110.00 | 108-111 | 22 |

The 355 side checks are exact too: every value in T816's `cells.csv`, all 30 rows of `tables.md`,
all 750 batch rows, the seeds and all 21 draw files.

## What this does and does not test

The issue fixes the seeds, so the draws repeat T816's when the streams match. This confirms that
the report's steps, coded again, give its numbers. It says nothing about other seeds.

The layouts were rebuilt with my own code. T813 committed only digests. V0 and V1 matched them byte
for byte. V2-V4 did not, because T813's plan gives no file format. Their counts, X and seed-790
gate arrays matched exactly. After my counts were pushed, T813's own builder matched all 30 file
digests and gave the same parsed pages as mine ([builders.csv](builders.csv)).

T790's unedited gate, control and score phases reproduced all 21 V0 outputs ([v0.csv](v0.csv)).

## Independence

Counts were pushed at 2c0edab6 before I opened any t816 or t813 script. No T816 log was opened.
I do not remember T816's code from an earlier task. T790 imports only the standard library.

Read before the counts, beyond T816's results and F909: T813's report, plan, tables, input
manifests and V1 counts, T790's plan and script, the F884, F900 and F1330 rows, and a few lines of
`results/t1241/README.md` (replay file names and T816 numbers, no code).

## Commands

`DL` is the local `dl` folder. Each work directory is new and outside the repository.

| Command | Exit |
|---|---:|
| `sh scripts/t1585_pilot.sh DL` | 0 |
| `sh scripts/t1585_run.sh DL <scratch>/work1` | 1 |
| `sh scripts/t1585_run.sh DL <scratch>/work2` | 0 |
| `sh scripts/t1585_after.sh DL <scratch>/after` | 0 |

The first run stopped at the layout check, before any sampling: my V1 builder changed 784 groups,
not 817, because its locus pattern missed page `fRos`. One pattern was fixed.

The second run made two recounts side by side (2 processes, nice 10). All 26 output files compare
equal ([cmp.txt](cmp.txt)). `t1585_after.sh` also runs twice and compares its outputs.

The [pilot](pilot.txt) took 0.618 s per pooled batch. K = 25 came from the issue.

## Text notes

No wrong number found in T816's report, tables, graph labels or F909.

One gap: `findings.csv:910` (F909) says "about 107 to 121 in V0" without naming a reading. It is
ZL's V0 B. IT2a's V0 B runs from 102.01 to 115.35.
