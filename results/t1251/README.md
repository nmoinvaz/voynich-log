# T1251 (#854): does T932 reproduce on a replay of its own scripts?

**supported.** All five data files T932 wrote are byte-identical on rerun, and every number in its
README and in F1019 that the committed scripts and data can produce matches.

Plan: [plan.md](plan.md). Outputs: [replay/](replay/). The full replay ran in 7 s, so no subset.

## Files

`cmp` of `results/t932/` against `results/t1251/replay/`.

| File | Lines | Result |
|---|---|---|
| counts.csv | 5 | identical |
| controls.csv | 64 | identical |
| gate.csv | 7 | identical |
| posthoc.csv | 101 | identical |
| verdict.txt | 1 | identical |

No replayed file is over 100 kB, so there is no `texts.sha256`.

## Numbers in F1019 and T932's README

| Number | T932 | Replay |
|---|---|---|
| Verdict | control-failed | control-failed |
| Bibles, texts | 38 | 38 |
| Bible languages | 19 | 19 |
| Bibles, natural-like / off-natural | 72.0% / 1.3% | 72.0% / 1.3% |
| Naibbe, texts | 2 | 2 |
| Naibbe, natural-like / off-natural | 0.0% / 100.0% | 0.0% / 100.0% |
| Order-1 chain, natural-like / off-natural | 19.3% / 0.0% | 19.3% / 0.0% |
| Order-2 chain, natural-like / off-natural | 7.7% / 0.3% | 7.7% / 0.3% |
| Order-3 chain, natural-like / off-natural | 36.0% / 0.0% | 36.0% / 0.0% |
| Timm, texts | 20 | 20 |
| Timm, natural-like / off-natural | 27.2% / 47.8% | 27.2% / 47.8% |
| Order-1 gate text, b (se) | -.014 (.009) | -.01400 (.00854) |
| 100 order-1 texts, b mean (sd) | -.001 (.008) | -.0009 (.0083) |
| 100 order-1 texts, mean natural-like | 4.2% | 4.21% |
| Order-1 texts above the 10% bar | 9 of 100 | 9 of 100 |
| Gate text below the mean | 1.6 sd | 1.58 sd |
| Naibbe text, words (T932's plan.md) | 34,809 | 34,809 |
| Naibbe second stretch, words | 20,886 | 20,886 |
| Pages with P loci and no language tag | 10 | 10 in each reading |

### Counts

| Reading | Units | Types | 3 | 4 | 5+ | Vowels | Replay |
|---|---|---|---|---|---|---|---|
| ZL3b | eva | 6,868 | 1,877 | 287 | 13 | a c e h n o u y | same |
| ZL3b | runs | 6,868 | 2,166 | 415 | 26 | a c ch eee eeee g h n o sh u y | same |
| IT2a | eva | 6,947 | 1,931 | 276 | 10 | a c e h n o y | same |
| IT2a | runs | 6,947 | 1,931 | 276 | 10 | a c e ee eee eeee h n o y | same |

As F1019 says, only ZL3b with run units makes `ch` and `sh` vowels.

## Not checked

T932's README says the pilot cut the second Naibbe stretch the same way and also joined benched
gallows in its runs counts. The pilot is not committed.

T932's `beside` step was not run then and was not run now. No manuscript slope was computed.

## Commands

From the worktree root.

| Command | Exit |
|---|---|
| `bash scripts/t1251_run.sh` | 0 |
| `t932_run.py DL REPO results/t1251/replay gate` | 0 |
| `t932_posthoc.py DL results/t1251/replay` | 0 |
| `t932_run.py DL REPO results/t1251/replay score` | 1 (`gate failed`, as T932) |
| `t1251_compare.py DL REPO` | 0 |

`DL` is `~/Source/voynich-log/dl` and `REPO` is `~/Source/voynich-research`. Each ran as
`nice -n 10 uv run -q --no-project --python 3.14 --with numpy python -I -B`. No old script was
patched. [t1251_run.sh](../../scripts/t1251_run.sh) copies T932's `plan.md` and `plan.sha256` into
the output folder, which `score` requires.
