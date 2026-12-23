# T1162: replay of T628 (issue #765)

**Verdict: supported.** T628's script, rerun unchanged, reproduces every number in `results/t628` and every number F704
quotes. 199 compared, 0 differ. `controls.json`, `controls.md` and `explore.md` are byte-identical. `t628.svg`
differs in one footnote line, the host name (AMD EPYC there, Apple M5 Pro here). T628 stays control-failed: the
page-local plant reaches 1.24x the model's share in A (needed 1.5x), 1.88x in B. The Voynich was not scored.

F704 says "about 70-90" split one-offs for the model; the files hold 70.5 (B) and 91 (A). It reproduces as written.

The replayed graph is [replay/t628.svg](replay/t628.svg).

## Commands

From the worktree root (branch runs/i765-t1162). WORK is a scratch folder for stdout.

| Command | Exit | Time |
|---|---:|---:|
| `scripts/t1162_run.sh WORK` | 0 | 4 s |
| `t628_local_parts.py ... results/t1162/replay controls` (inside it) | 0 | 2 s |
| `t628_local_parts.py ... results/t1162/replay explore` (inside it) | 0 | 2 s |
| `cmp` of each stage's stdout with its `.md` (inside it) | 0 | |
| `python3.14 -I -B scripts/t1162_compare.py` | 0 | |

The full script arguments are in [plan.md](plan.md). Python 3.14, one process at `nice -n 10`, no patch, no solver,
no drift values. Data hashes are in `inputs.sha256`, replayed file hashes in `replay/texts.sha256`, all compared
values in `compare.csv`.

## Compared

| File | T628 sha256 (first 16) | Replay sha256 (first 16) | cmp |
|---|---|---|---|
| controls.json | b135b85400b6eeec | b135b85400b6eeec | identical |
| controls.md | bab7f6157b01329a | bab7f6157b01329a | identical |
| explore.md | 1219be5b770e798f | 1219be5b770e798f | identical |
| t628.svg | 716fd73837334385 | cf41255325cd6179 | differs |

| Source | Compared | Equal |
|---|---:|---:|
| controls.json | 74 | 74 |
| controls.md | 68 | 68 |
| explore.md | 41 | 41 |
| F704 | 15 | 15 |
| t628.svg | 1 | 1 |

### F704's numbers

| Quoted | F704 | Replay | Equal |
|---|---:|---:|---|
| planted reaches, A | 1.24x | 1.24x | yes |
| planted reaches, B | 1.88x | 1.88x | yes |
| planted needed | 1.5x | 1.5x | yes |
| model share range between draws, A | 2-23% | 2-23% | yes |
| model share range between draws, B | 7-62% | 7-62% | yes |
| split one-offs under the plant, A | 91 to 39 | 91 to 39 | yes |
| model share, A | 11.8% | 11.8% | yes |
| model share, B | 31.5% | 31.5% | yes |
| planted share, A | 14.7% | 14.7% | yes |
| planted share, B | 59.3% | 59.3% | yes |
| words shuffled against model, A | -7.8% | -7.8% | yes |
| words shuffled against model, B | +3.9% | +3.9% | yes |
| split counts equal T592's point in every draw | yes | yes | yes |
| Voynich not scored | yes | yes | yes |
| model split one-offs, B and A | about 70-90 | 70.5 and 91.0 | yes |

### Every number in controls.json

| Key | T628 | Replay | Equal |
|---|---:|---:|---|
| ok | False | False | yes |
| c1 | True | True | yes |
| c2 | False | False | yes |
| c3 | True | True | yes |
| planted_ratio.A | 1.2402830311725577 | 1.2402830311725577 | yes |
| planted_ratio.B | 1.882858768673208 | 1.882858768673208 | yes |
| flat_rel.A | -0.07835826494020916 | -0.07835826494020916 | yes |
| flat_rel.B | 0.03867094272076379 | 0.03867094272076379 | yes |
| A.model.share | 0.11827956989247312 | 0.11827956989247312 | yes |
| A.model.low | 0.021505376344086023 | 0.021505376344086023 | yes |
| A.model.high | 0.22772277227722773 | 0.22772277227722773 | yes |
| A.model.share_both | 0.0 | 0.0 | yes |
| A.model.empty_draws | 0 | 0 | yes |
| A.model.count_mismatch | 0 | 0 | yes |
| A.model.section_words | 11194 | 11194 | yes |
| A.model.words | 4050.0 | 4050.0 | yes |
| A.model.splits | 91.0 | 91.0 | yes |
| A.model.local | 10.5 | 10.5 | yes |
| A.model.oneoff | 1231.0 | 1231.0 | yes |
| A.planted.share | 0.14670014347202295 | 0.14670014347202295 | yes |
| A.planted.low | 0.0 | 0.0 | yes |
| A.planted.high | 0.3055555555555556 | 0.3055555555555556 | yes |
| A.planted.share_both | 0.0 | 0.0 | yes |
| A.planted.empty_draws | 0 | 0 | yes |
| A.planted.count_mismatch | 0 | 0 | yes |
| A.planted.section_words | 11194 | 11194 | yes |
| A.planted.words | 4050.0 | 4050.0 | yes |
| A.planted.splits | 39.0 | 39.0 | yes |
| A.planted.local | 6.0 | 6.0 | yes |
| A.planted.oneoff | 525.5 | 525.5 | yes |
| A.flat.share | 0.10901138801782473 | 0.10901138801782473 | yes |
| A.flat.low | 0.03571428571428571 | 0.03571428571428571 | yes |
| A.flat.high | 0.24468085106382978 | 0.24468085106382978 | yes |
| A.flat.share_both | 0.0 | 0.0 | yes |
| A.flat.empty_draws | 0 | 0 | yes |
| A.flat.count_mismatch | 0 | 0 | yes |
| A.flat.section_words | 11194 | 11194 | yes |
| A.flat.words | 4050.0 | 4050.0 | yes |
| A.flat.splits | 89.0 | 89.0 | yes |
| A.flat.local | 10.0 | 10.0 | yes |
| A.flat.oneoff | 1243.0 | 1243.0 | yes |
| B.model.share | 0.3150375939849624 | 0.3150375939849624 | yes |
| B.model.low | 0.06666666666666667 | 0.06666666666666667 | yes |
| B.model.high | 0.6162790697674418 | 0.6162790697674418 | yes |
| B.model.share_both | 0.03333333333333333 | 0.03333333333333333 | yes |
| B.model.empty_draws | 0 | 0 | yes |
| B.model.count_mismatch | 0 | 0 | yes |
| B.model.section_words | 23034 | 23034 | yes |
| B.model.words | 4144.0 | 4144.0 | yes |
| B.model.splits | 70.5 | 70.5 | yes |
| B.model.local | 22.0 | 22.0 | yes |
| B.model.oneoff | 923.5 | 923.5 | yes |
| B.planted.share | 0.5931712962962963 | 0.5931712962962963 | yes |
| B.planted.low | 0.17142857142857143 | 0.17142857142857143 | yes |
| B.planted.high | 0.8478260869565217 | 0.8478260869565217 | yes |
| B.planted.share_both | 0.11696306429548564 | 0.11696306429548564 | yes |
| B.planted.empty_draws | 0 | 0 | yes |
| B.planted.count_mismatch | 0 | 0 | yes |
| B.planted.section_words | 23034 | 23034 | yes |
| B.planted.words | 4144.0 | 4144.0 | yes |
| B.planted.splits | 36.0 | 36.0 | yes |
| B.planted.local | 21.0 | 21.0 | yes |
| B.planted.oneoff | 406.5 | 406.5 | yes |
| B.flat.share | 0.3272203947368421 | 0.3272203947368421 | yes |
| B.flat.low | 0.045454545454545456 | 0.045454545454545456 | yes |
| B.flat.high | 0.6071428571428571 | 0.6071428571428571 | yes |
| B.flat.share_both | 0.03194743400928968 | 0.03194743400928968 | yes |
| B.flat.empty_draws | 0 | 0 | yes |
| B.flat.count_mismatch | 0 | 0 | yes |
| B.flat.section_words | 23034 | 23034 | yes |
| B.flat.words | 4144.0 | 4144.0 | yes |
| B.flat.splits | 74.0 | 74.0 | yes |
| B.flat.local | 24.5 | 24.5 | yes |
| B.flat.oneoff | 939.0 | 939.0 | yes |

### explore.md

| Text | Section | Share | Lowest | Highest | Split one-offs | With local part | Ratio | Equal |
|---|---|---:|---:|---:|---:|---:|---:|---|
| model | A | 11.8% | 2.2% | 22.8% | 91 | 10 | 1.00 | yes |
| strong plant k30 | A | 0.0% | 0.0% | 50.0% | 3 | 0 | 0.00 | yes |
| model | B | 31.5% | 6.7% | 61.6% | 70 | 22 | 1.00 | yes |
| strong plant k30 | B | 0.0% | 0.0% | 100.0% | 2 | 0 | 0.00 | yes |
