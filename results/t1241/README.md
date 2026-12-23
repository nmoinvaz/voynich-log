# T1241 · Does T816 reproduce?

[Issue 844](https://github.com/nmoinvaz/voynich-log/issues/844) · [Plan](plan.md) ·
[Values](compare.csv) · [Replayed files](replay/) · [Logs](logs/)

**Verdict: supported.** T816's scripts reproduce T816 exactly on the current data. All 27 replayed
files are byte-identical to `results/t816`, and all 445 listed numbers match, including every
number in F909. The replay was full, with no subset.

| Check | Result |
|---|---|
| T790 V0 outputs, rerun inside the check step | 21 of 21 identical |
| Draw files (25 batches of 20 plus one run of 1,000) | 21 of 21 identical |
| `frozen.json`, `batches.csv`, `cells.csv`, `decision.txt`, `tables.md`, `spread.svg` | 6 of 6 identical |
| Regeneration of the draws within this replay (`verify`) | passed |
| Broken random stream (`--mutate=rng`) | failed as required |
| Broken tie rule (`--mutate=tie`) | failed as required |

## Commands and exit codes

Run from the worktree root on the Mac mini (M5 Pro) with python3.14 `-I -B` at `nice -n 10`.
`DL` is `~/Source/voynich-log/dl`.

| Command | Exit | Seconds |
|---|---:|---:|
| `t816_pilot.py "$DL"` (unchanged, before the plan) | 0 | 1 |
| `t1241_bar.py "$DL" check` | 0 | 13 |
| `t1241_bar.py "$DL" sample pooled` | 0 | 297 |
| `t1241_bar.py "$DL" sample split` | 0 | 285 |
| `t1241_bar.py "$DL" verify pooled` | 0 | 288 |
| `t1241_bar.py "$DL" verify split` | 0 | 279 |
| `t1241_summary.py` | 0 | 3 |
| `t1241_graph.py` | 0 | <1 |
| `t1241_bar.py "$DL" --mutate=rng` | 1 | <1 |
| `t1241_summary.py --mutate=tie` | 1 | <1 |
| `t1241_compare.py` | 0 | <1 |

The pooled and split workers ran side by side, so no more than two processes ran at once.

## Notes

* The patched copies `t1241_bar.py`, `t1241_summary.py` and `t1241_graph.py` differ from T816's
  scripts in one line each, to send output to `replay/`. The plan lists the changes.
* `replay/pilot.txt` and `replay/machine.txt` are copies of T816's, used as inputs. They are not
  counted as reproduced.
* The pilot here took 0.526 s per batch and gives K = 25, as recorded. The rule switches to K = 50
  at 0.50 s, so a slightly faster machine would pick 50. T816 says to keep the recorded pilot on a
  replay.
* No script calls the solver or computes drift.

## Every compared number

### Files

| File | Bytes | Identical |
|---|---:|---|
| batches.csv | 32256 | yes |
| cells.csv | 2225 | yes |
| decision.txt | 10 | yes |
| draws/V0_IT2a_A.json | 4649 | yes |
| draws/V0_IT2a_B.json | 5011 | yes |
| draws/V0_IT2a_pooled.json | 6149 | yes |
| draws/V0_ZL3b_A.json | 4649 | yes |
| draws/V0_ZL3b_B.json | 5281 | yes |
| draws/V0_ZL3b_pooled.json | 6149 | yes |
| draws/V1_ZL3b_A.json | 4649 | yes |
| draws/V1_ZL3b_B.json | 5286 | yes |
| draws/V1_ZL3b_pooled.json | 6149 | yes |
| draws/V2_IT2a_A.json | 4649 | yes |
| draws/V2_IT2a_B.json | 5000 | yes |
| draws/V2_IT2a_pooled.json | 6149 | yes |
| draws/V2_ZL3b_A.json | 4649 | yes |
| draws/V2_ZL3b_B.json | 5256 | yes |
| draws/V2_ZL3b_pooled.json | 6149 | yes |
| draws/V3_ZL3b_A.json | 4649 | yes |
| draws/V3_ZL3b_B.json | 5260 | yes |
| draws/V3_ZL3b_pooled.json | 6149 | yes |
| draws/V4_ZL3b_A.json | 4649 | yes |
| draws/V4_ZL3b_B.json | 5294 | yes |
| draws/V4_ZL3b_pooled.json | 6149 | yes |
| frozen.json | 5646 | yes |
| spread.svg | 18054 | yes |
| tables.md | 3732 | yes |

### F909

| Source | Number | Logged | Replayed | Match |
|---|---|---:|---:|---|
| findings.csv:910 | verdict | supported | supported | yes |
| findings.csv:910 | ZL3b V0 B fresh batches cleared, of 25 | 23 | 23 | yes |
| findings.csv:910 | ZL3b V0 B X | 120 | 120 | yes |
| findings.csv:910 | ZL3b V0 B 1,000-draw bar | 116.05 | 116.05 | yes |
| findings.csv:910 | ZL3b V0 B label | draw-dependent | draw-dependent | yes |
| findings.csv:910 | IT2a V0 B fresh batches cleared, of 25 | 19 | 19 | yes |
| findings.csv:910 | IT2a V0 B X | 112 | 112 | yes |
| findings.csv:910 | IT2a V0 B 1,000-draw bar | 110.00 | 110.00 | yes |
| findings.csv:910 | IT2a V0 B label | draw-dependent | draw-dependent | yes |
| findings.csv:910 | B layouts with X above the 1,000-draw bar, of 10 | 10 | 10 | yes |
| findings.csv:910 | B layouts with X above the bootstrap upper end, of 10 | 10 | 10 | yes |
| findings.csv:910 | V1 ZL3b B X | 122 | 122 | yes |
| findings.csv:910 | V1 ZL3b B original bar | 129.35 | 129.35 | yes |
| findings.csv:910 | V1 ZL3b B fresh batches cleared, of 25 | 25 | 25 | yes |
| findings.csv:910 | V1 ZL3b B long bar | 116.00 | 116.00 | yes |
| findings.csv:910 | ZL3b B V0 1,000-draw bar | 116.05 | 116.05 | yes |
| findings.csv:910 | ZL3b B V1 1,000-draw bar | 116.00 | 116.00 | yes |
| findings.csv:910 | ZL3b B V2 1,000-draw bar | 115.00 | 115.00 | yes |
| findings.csv:910 | ZL3b B V3 1,000-draw bar | 114.00 | 114.00 | yes |
| findings.csv:910 | ZL3b B V4 1,000-draw bar | 117.00 | 117.00 | yes |
| findings.csv:910 | ZL3b V0 B 20-draw bar p5, rounded | 107 | 107 | yes |
| findings.csv:910 | ZL3b V0 B 20-draw bar p95, rounded | 121 | 121 | yes |
| findings.csv:910 | IT2a B long bar in every layout | 110.00 | 110.00 | yes |
| findings.csv:910 | batches per input | 25 | 25 | yes |
| findings.csv:910 | draws per batch | 20 | 20 | yes |
| findings.csv:910 | draws in the long run | 1000 | 1000 | yes |
| findings.csv:910 | bootstrap resamples (read from the script) | 2000 | 2000 | yes |
| findings.csv:910 | V0 outputs reproduced | 21 | 21 | yes |
| findings.csv:910 | A and B draw files | 14 | 14 | yes |

### T816 README

| Source | Number | Logged | Replayed | Match |
|---|---|---:|---:|---|
| results/t816/README.md:21 | B ZL V0 X | 120 | 120 | yes |
| results/t816/README.md:21 | B ZL V0 original bar | 114.50 | 114.50 | yes |
| results/t816/README.md:21 | B ZL V0 batch median | 113.80 | 113.80 | yes |
| results/t816/README.md:21 | B ZL V0 batch p5–p95 | 107.35–120.72 | 107.35–120.72 | yes |
| results/t816/README.md:21 | B ZL V0 long bar | 116.05 | 116.05 | yes |
| results/t816/README.md:21 | B ZL V0 bootstrap 90% | 116–118 | 116–118 | yes |
| results/t816/README.md:21 | B ZL V0 X above | 23/25 | 23/25 | yes |
| results/t816/README.md:21 | B ZL V0 label | Draw-dependent | Draw-dependent | yes |
| results/t816/README.md:22 | B ZL V1 X | 122 | 122 | yes |
| results/t816/README.md:22 | B ZL V1 original bar | 129.35 | 129.35 | yes |
| results/t816/README.md:22 | B ZL V1 batch median | 111.45 | 111.45 | yes |
| results/t816/README.md:22 | B ZL V1 batch p5–p95 | 106.49–118.31 | 106.49–118.31 | yes |
| results/t816/README.md:22 | B ZL V1 long bar | 116.00 | 116.00 | yes |
| results/t816/README.md:22 | B ZL V1 bootstrap 90% | 115–117 | 115–117 | yes |
| results/t816/README.md:22 | B ZL V1 X above | 25/25 | 25/25 | yes |
| results/t816/README.md:22 | B ZL V1 label | Stable above | Stable above | yes |
| results/t816/README.md:23 | B ZL V2 X | 120 | 120 | yes |
| results/t816/README.md:23 | B ZL V2 original bar | 110.20 | 110.20 | yes |
| results/t816/README.md:23 | B ZL V2 batch median | 110.20 | 110.20 | yes |
| results/t816/README.md:23 | B ZL V2 batch p5–p95 | 106.29–119.93 | 106.29–119.93 | yes |
| results/t816/README.md:23 | B ZL V2 long bar | 115.00 | 115.00 | yes |
| results/t816/README.md:23 | B ZL V2 bootstrap 90% | 114–117 | 114–117 | yes |
| results/t816/README.md:23 | B ZL V2 X above | 23/25 | 23/25 | yes |
| results/t816/README.md:23 | B ZL V2 label | Draw-dependent | Draw-dependent | yes |
| results/t816/README.md:24 | B ZL V3 X | 120 | 120 | yes |
| results/t816/README.md:24 | B ZL V3 original bar | 111.70 | 111.70 | yes |
| results/t816/README.md:24 | B ZL V3 batch median | 113.35 | 113.35 | yes |
| results/t816/README.md:24 | B ZL V3 batch p5–p95 | 107.10–119.91 | 107.10–119.91 | yes |
| results/t816/README.md:24 | B ZL V3 long bar | 114.00 | 114.00 | yes |
| results/t816/README.md:24 | B ZL V3 bootstrap 90% | 113–116 | 113–116 | yes |
| results/t816/README.md:24 | B ZL V3 X above | 23/25 | 23/25 | yes |
| results/t816/README.md:24 | B ZL V3 label | Draw-dependent | Draw-dependent | yes |
| results/t816/README.md:25 | B ZL V4 X | 122 | 122 | yes |
| results/t816/README.md:25 | B ZL V4 original bar | 114.25 | 114.25 | yes |
| results/t816/README.md:25 | B ZL V4 batch median | 116.05 | 116.05 | yes |
| results/t816/README.md:25 | B ZL V4 batch p5–p95 | 107.45–124.84 | 107.45–124.84 | yes |
| results/t816/README.md:25 | B ZL V4 long bar | 117.00 | 117.00 | yes |
| results/t816/README.md:25 | B ZL V4 bootstrap 90% | 115–118 | 115–118 | yes |
| results/t816/README.md:25 | B ZL V4 X above | 22/25 | 22/25 | yes |
| results/t816/README.md:25 | B ZL V4 label | Draw-dependent | Draw-dependent | yes |
| results/t816/README.md:26 | B IT V0 X | 112 | 112 | yes |
| results/t816/README.md:26 | B IT V0 original bar | 109.20 | 109.20 | yes |
| results/t816/README.md:26 | B IT V0 batch median | 107.05 | 107.05 | yes |
| results/t816/README.md:26 | B IT V0 batch p5–p95 | 102.01–115.35 | 102.01–115.35 | yes |
| results/t816/README.md:26 | B IT V0 long bar | 110.00 | 110.00 | yes |
| results/t816/README.md:26 | B IT V0 bootstrap 90% | 109–111 | 109–111 | yes |
| results/t816/README.md:26 | B IT V0 X above | 19/25 | 19/25 | yes |
| results/t816/README.md:26 | B IT V0 label | Draw-dependent | Draw-dependent | yes |
| results/t816/README.md:26 | B IT V1 X | 112 | 112 | yes |
| results/t816/README.md:26 | B IT V1 original bar | 109.20 | 109.20 | yes |
| results/t816/README.md:26 | B IT V1 batch median | 107.05 | 107.05 | yes |
| results/t816/README.md:26 | B IT V1 batch p5–p95 | 102.01–115.35 | 102.01–115.35 | yes |
| results/t816/README.md:26 | B IT V1 long bar | 110.00 | 110.00 | yes |
| results/t816/README.md:26 | B IT V1 bootstrap 90% | 109–111 | 109–111 | yes |
| results/t816/README.md:26 | B IT V1 X above | 19/25 | 19/25 | yes |
| results/t816/README.md:26 | B IT V1 label | Draw-dependent | Draw-dependent | yes |
| results/t816/README.md:27 | B IT V2 X | 112 | 112 | yes |
| results/t816/README.md:27 | B IT V2 original bar | 105.25 | 105.25 | yes |
| results/t816/README.md:27 | B IT V2 batch median | 106.40 | 106.40 | yes |
| results/t816/README.md:27 | B IT V2 batch p5–p95 | 101.29–113.85 | 101.29–113.85 | yes |
| results/t816/README.md:27 | B IT V2 long bar | 110.00 | 110.00 | yes |
| results/t816/README.md:27 | B IT V2 bootstrap 90% | 108–111 | 108–111 | yes |
| results/t816/README.md:27 | B IT V2 X above | 22/25 | 22/25 | yes |
| results/t816/README.md:27 | B IT V2 label | Draw-dependent | Draw-dependent | yes |
| results/t816/README.md:27 | B IT V3 X | 112 | 112 | yes |
| results/t816/README.md:27 | B IT V3 original bar | 105.25 | 105.25 | yes |
| results/t816/README.md:27 | B IT V3 batch median | 106.40 | 106.40 | yes |
| results/t816/README.md:27 | B IT V3 batch p5–p95 | 101.29–113.85 | 101.29–113.85 | yes |
| results/t816/README.md:27 | B IT V3 long bar | 110.00 | 110.00 | yes |
| results/t816/README.md:27 | B IT V3 bootstrap 90% | 108–111 | 108–111 | yes |
| results/t816/README.md:27 | B IT V3 X above | 22/25 | 22/25 | yes |
| results/t816/README.md:27 | B IT V3 label | Draw-dependent | Draw-dependent | yes |
| results/t816/README.md:27 | B IT V4 X | 112 | 112 | yes |
| results/t816/README.md:27 | B IT V4 original bar | 105.25 | 105.25 | yes |
| results/t816/README.md:27 | B IT V4 batch median | 106.40 | 106.40 | yes |
| results/t816/README.md:27 | B IT V4 batch p5–p95 | 101.29–113.85 | 101.29–113.85 | yes |
| results/t816/README.md:27 | B IT V4 long bar | 110.00 | 110.00 | yes |
| results/t816/README.md:27 | B IT V4 bootstrap 90% | 108–111 | 108–111 | yes |
| results/t816/README.md:27 | B IT V4 X above | 22/25 | 22/25 | yes |
| results/t816/README.md:27 | B IT V4 label | Draw-dependent | Draw-dependent | yes |
| results/t816/README.md:6 | both V0 B readings draw-dependent | 2 | 2 | yes |
| results/t816/README.md:13 | V4 ZL3b B X equals V1's | 122 | 122 | yes |
| results/t816/README.md:14 | V4 minus V1 long bar, ZL3b B | 1 | 1 | yes |
| results/t816/README.md:56 | archived V0 outputs matched | 21 | 21 | yes |
| results/t816/README.md:59 | requested cells | 30 | 30 | yes |
| results/t816/README.md:59 | distinct ordered inputs | 21 | 21 | yes |

Every value in `cells.csv` is also listed in [compare.csv](compare.csv). The
per-batch values in `batches.csv` are covered by the byte comparison above.
