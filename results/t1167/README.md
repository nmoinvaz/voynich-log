# T1167: does T656 reproduce on a replay of its own scripts?

**Verdict: supported.** Every file T656 wrote comes back byte for byte: 71 of 71, including both
seed-0 texts and the graph. All quoted numbers checked in T656's report, plan and F745 rebuild from the
replay. T656's own verdict, control-failed, follows again: control 3 fails on H-U with 3 of 20.

T656's six scripts ran unchanged, with their own seeds, on the current ZL3b-n and IT2a-n copies.
No patched copy, path fix or worker limit was needed. No solver and no `js()` drift are involved.

The released hand map and `text16e6.evt` were not on this machine. They were refetched from the public
repository at the commit in `results/t457/sources.md`, and their SHA-256 match it (see `plan.md`).

![p of every control seed, replayed](replay/t656.svg)

## Commands

From the worktree root, one process, one thread, `nice -n 10`, 46 s in all. `plan.md` has the full
arguments. Python 3.10.22, NumPy 1.26.4, SciPy 1.10.1, scikit-learn 1.1.3, arm64 (T656's environment).

| Command (`scripts/t1167_run.sh`) | Exit | Seconds |
|---|---:|---:|
| `t656_counts` | 0 | 1 |
| `t656_controls c1` | 0 | 4 |
| `t656_controls c2 0 19` | 0 | 4 |
| `t656_controls c3 0 19` | 0 | 11 |
| `t656_controls c4 0 19` | 0 | 10 |
| `t656_falsepos 0 49` | 0 | 2 |
| `t656_falsepos 50 199` | 0 | 4 |
| `t656_falsepos 200 349` | 0 | 4 |
| `t656_falsepos 350 499` | 0 | 3 |
| `t656_texts` | 0 | 3 |
| `t656_graph.py` (python3.14) | 0 | under 1 |
| `t1167_compare.py DATA MAP_REPO` (Python 3.10 as above) | 0 | |

## Every compared number

"same" means the phrase, rebuilt from the replayed files, is found in the old text. The `files` row is
`cmp` or SHA-256 against `results/t656/`. Also in `compare.csv`.

| Source | Quoted in T656 (rebuilt from the replay) | Replay | Note |
|---|---|---|---|
| F745 | control-failed | same | replay gates: c1 pass, c2 20/20, c3 failed gap ['H-U'] |
| t656.md | **Verdict: control-failed.** | same |  |
| t656.md | H-U: 3 of 20 shuffled labelings | same |  |
| F745 | (3 of 20 labelings at p < .05 on H-U, bar 2) | same |  |
| F745 | (S-H 0/20, S-X 1/20) | same |  |
| F745 | planted section words were found 20/20 | same |  |
| F745 | planted 5% hand words found 1/20 | same |  |
| F745 | T457's .1228 / .0921 reproduced | same |  |
| t656.md | both give .122785 (same hand and section, other quire) and .0921475 (nothing shared) | same |  |
| F745 | T457 reproduced to 1e-12 | same | c1 pass is True, max difference 0 |
| t656.md | \| S \| same hand, same section \| 3,839 \| 179 \| | same |  |
| plan.md | \| S \| same hand, same section \| 3,839 \| 179 \| | same |  |
| t656.md | \| H \| same hand, other section \| 2,611 \| 216 \| | same |  |
| plan.md | \| H \| same hand, other section \| 2,611 \| 216 \| | same |  |
| t656.md | \| X \| other hand, same section \| 2,936 \| 141 \| | same |  |
| plan.md | \| X \| other hand, same section \| 2,936 \| 141 \| | same |  |
| t656.md | \| U \| other hand, other section \| 12,807 \| 218 \| | same |  |
| plan.md | \| U \| other hand, other section \| 12,807 \| 218 \| | same |  |
| F745 | cross-quire pairs: S 3,839, H 2,611, X 2,936, U 12,807 (same in ZL and IT2a) | same | IT2a equal is True |
| t656.md | (218 pages each) | same |  |
| plan.md | (218 pages, 22,193 cross-quire pairs each) | same |  |
| F745 | S is 94% hand 1, X 99% herbal | same |  |
| plan.md | S: 3,590 of 3,839 pairs are hand 1; 3,682 are herbal. | same |  |
| plan.md | X: 2,904 of 2,936 are herbal; 1,626 are hand 1 against hand 2. | same |  |
| plan.md | H: 1,410 are hand 1 herbal against hand 1 pharma; 380 are hand 2 herbal against hand 2 bio. | same |  |
| plan.md | 103 pages in 6 strata | same | section shuffled |
| plan.md | 64 pages in 6 strata | same | hand shuffled |
| plan.md | IT2a, section shuffled: 101 pages in 6 strata | same | plan says only that IT2a differs by a few pages |
| plan.md | IT2a, hand shuffled: 64 pages in 6 strata | same | plan says only that IT2a differs by a few pages |
| F745 | moves only 64 pages | same |  |
| t656.md | can move only 64 pages | same |  |
| t656.md | The section null moves 103 pages | same |  |
| t656.md | No hand 1 page moves except its one cosmo page | same | movable hand 1 pages: 1 |
| t656.md | Hand 1 writes A (107 of 108 pages) | same |  |
| t656.md | hands 2, 3 and 5 write B (all but f58r and f58v, hand 3's two A pages) | same | non-B pages: f58r f58v |
| t656.md | hand 4's pages carry no language (all but f85r2, B) | same | with a language: [('f85r2', 'B')] |
| plan.md | (27) form their own language stratum | same |  |
| plan.md | f85r2 (map 4, ZL 2) | same |  |
| t656.md | \| 2 planted section words \| S-H \| 20 of 20 \| 20 of 20 \| .0002 \| p < .01 in at least 18 \| pass | same |  |
| t656.md | \| 3 labels shuffled \| S-H \| 0 of 20 \| 0 of 20 \| .414 \| p < .05 in at most 2 \| pass | same |  |
| t656.md | \| 3 labels shuffled \| S-X \| 0 of 20 \| 1 of 20 \| .508 \| p < .05 in at most 2 \| pass | same |  |
| t656.md | \| 3 labels shuffled \| H-U \| 0 of 20 \| 3 of 20 \| .480 \| p < .05 in at most 2 \| **fail** | same |  |
| t656.md | \| 4 planted hand words (not gating) \| S-X \| 9 of 20 \| 20 of 20 \| .011 \| none \|  | same |  |
| t656.md | \| 4 planted hand words (not gating) \| H-U \| 1 of 20 \| 18 of 20 \| .028 \| none \|  | same |  |
| t656.md | (p .0001 to .0007) | same |  |
| t656.md | on the 179 pages that take part in an S pair | same |  |
| t656.md | The H-U p values under .05 were .015, .026 and .026. | same |  |
| t656.md | the null mean of H-U is .043 against an observed .046 | same | seed 0; mean of 20 seeds .043 and .046 |
| t656.md | \| H-U \| 27 of 500 (5.4%) \| 6 of 500 (1.2%) \| | same |  |
| t656.md | \| S-X \| 22 of 500 (4.4%) \| 4 of 500 (0.8%) \| | same |  |
| F745 | 500 more labelings give H-U at p < .05 in 5.4% | same |  |
| F745 | (3+ of 20 at 7.5%, at least one of three gaps 21%) | same |  |
| t656.md | 3 or more of 20 happens 7.5% of the time | same |  |
| t656.md | was about 21% even with a correct null | same |  |
| files | 71 files under results/t656 other than the two .md | same | 71 identical, 2 of them by SHA-256 |

## Files

- `plan.md`, `run.log`: plan committed before any run, and the output of every step.
- `replay/`: the replayed outputs. The two seed-0 texts are over 100 kB, so only `texts.sha256` is kept.
- `compare.csv`, `graph_table.md`: the comparison and the graph script's printed table.
- `scripts/t1167_run.sh`, `scripts/t1167_compare.py`.
