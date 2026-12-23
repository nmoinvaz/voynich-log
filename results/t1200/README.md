# T1200 (#803): does T933 reproduce on a replay of its own scripts?

**supported.** 7 of 7 output files are byte-identical to `results/t933/`, and 103 of 103 logged
values match. T933's verdict stays undecided.

## Files

| File | Against `results/t933/` |
|---|---|
| `counts.csv` | identical |
| `controls.csv` | identical |
| `gate.csv` | identical |
| `results.csv` | identical |
| `verdict.txt` | identical |
| `beside.csv` | identical |
| `chain.csv` | identical |

## Logged numbers

`README.md` and `plan.md` are T933's. Gate rates are recounted from the 300 draws of each text, ties rounded up. The
order-2 chain's off-natural rate is exactly 117 of 6,000 (1.95%), which T933 wrote as 2.0%. The Timm rows are checked
against `results/t932/controls.csv`, which was not rerun.

| Value | Where logged | Logged | Replayed | Same |
|---|---|---|---|---|
| verdict | README.md:3 | undecided | undecided | yes |
| gate bible texts | README.md:11 | 38 | 38 | yes |
| gate bible natural-like | README.md:11 | 71.7% | 71.7% | yes |
| gate bible off-natural | README.md:11 | 1.3% | 1.3% | yes |
| gate bible result | README.md:11 | pass | pass | yes |
| gate naibbe texts | README.md:12 | 2 | 2 | yes |
| gate naibbe natural-like | README.md:12 | 0.0% | 0.0% | yes |
| gate naibbe off-natural | README.md:12 | 100.0% | 100.0% | yes |
| gate naibbe result | README.md:12 | pass | pass | yes |
| gate chain1 texts | README.md:13 | 20 | 20 | yes |
| gate chain1 natural-like | README.md:13 | 2.8% | 2.8% | yes |
| gate chain1 off-natural | README.md:13 | 4.1% | 4.1% | yes |
| gate chain1 result | README.md:13 | pass | pass | yes |
| gate chain2 texts | README.md:14 | 20 | 20 | yes |
| gate chain2 natural-like | README.md:14 | 5.8% | 5.8% | yes |
| gate chain2 off-natural | README.md:14 | 2.0% | 2.0% | yes |
| gate chain2 result | README.md:14 | beside | beside | yes |
| gate chain3 texts | README.md:15 | 20 | 20 | yes |
| gate chain3 natural-like | README.md:15 | 70.8% | 70.8% | yes |
| gate chain3 off-natural | README.md:15 | 0.0% | 0.0% | yes |
| gate chain3 result | README.md:15 | beside | beside | yes |
| ZL3b eva types 3+ | README.md:23 | 2,177 | 2,177 | yes |
| ZL3b eva b | README.md:23 | -.247 | -.247 | yes |
| ZL3b eva se | README.md:23 | .027 | .027 | yes |
| ZL3b eva b + 2se | README.md:23 | -.193 | -.193 | yes |
| ZL3b eva call | README.md:23 | off-natural | off-natural | yes |
| ZL3b runs types 3+ | README.md:24 | 2,177 | 2,177 | yes |
| ZL3b runs b | README.md:24 | -.210 | -.210 | yes |
| ZL3b runs se | README.md:24 | .023 | .023 | yes |
| ZL3b runs b + 2se | README.md:24 | -.16496 | -.16496 | yes |
| ZL3b runs call | README.md:24 | neither | neither | yes |
| IT2a eva types 3+ | README.md:25 | 2,217 | 2,217 | yes |
| IT2a eva b | README.md:25 | -.227 | -.227 | yes |
| IT2a eva se | README.md:25 | .029 | .029 | yes |
| IT2a eva b + 2se | README.md:25 | -.169 | -.169 | yes |
| IT2a eva call | README.md:25 | off-natural | off-natural | yes |
| IT2a runs types 3+ | README.md:26 | 2,217 | 2,217 | yes |
| IT2a runs b | README.md:26 | -.190 | -.190 | yes |
| IT2a runs se | README.md:26 | .025 | .025 | yes |
| IT2a runs b + 2se | README.md:26 | -.141 | -.141 | yes |
| IT2a runs call | README.md:26 | neither | neither | yes |
| ZL3b runs margin | README.md:28 | less than .0001 | less than .0001 | yes |
| IT2a eva margin | README.md:28 | .004 | .004 | yes |
| Bible stretches | README.md:32 | 38 | 38 | yes |
| lowest Bible b | README.md:32 | -.165 | -.165 | yes |
| variants below every Bible | README.md:32 | All four | All four | yes |
| Bible b range | README.md:36 | -.165 to +.087 | -.165 to +.087 | yes |
| Voynich b range | README.md:37 | -.247 to -.190 | -.247 to -.190 | yes |
| Naibbe b | README.md:39 | -.48 and -.46 | -.48 and -.46 | yes |
| Timm texts (T932 file) | README.md:38 | 20 | 20 | yes |
| Timm b range (T932 file) | README.md:38 | -.30 to -.10 | -.30 to -.10 | yes |
| ZL3b eva chain manuscript b | README.md:47 | -.247 | -.247 | yes |
| ZL3b eva chain mean | README.md:47 | -.104 | -.104 | yes |
| ZL3b eva chain lowest | README.md:47 | -.142 | -.142 | yes |
| ZL3b eva chain natural-like | README.md:47 | 20 of 20 | 20 of 20 | yes |
| ZL3b runs chain manuscript b | README.md:48 | -.210 | -.210 | yes |
| ZL3b runs chain mean | README.md:48 | -.083 | -.083 | yes |
| ZL3b runs chain lowest | README.md:48 | -.113 | -.113 | yes |
| ZL3b runs chain natural-like | README.md:48 | 20 of 20 | 20 of 20 | yes |
| IT2a eva chain manuscript b | README.md:49 | -.227 | -.227 | yes |
| IT2a eva chain mean | README.md:49 | -.102 | -.102 | yes |
| IT2a eva chain lowest | README.md:49 | -.124 | -.124 | yes |
| IT2a eva chain natural-like | README.md:49 | 20 of 20 | 20 of 20 | yes |
| IT2a runs chain manuscript b | README.md:50 | -.190 | -.190 | yes |
| IT2a runs chain mean | README.md:50 | -.078 | -.078 | yes |
| IT2a runs chain lowest | README.md:50 | -.110 | -.110 | yes |
| IT2a runs chain natural-like | README.md:50 | 20 of 20 | 20 of 20 | yes |
| manuscript below every chain | README.md:43 | below all 20 chains | below all 20 chains | yes |
| ZL3b eva A | README.md:56 | -.313 off | -.313 off | yes |
| ZL3b eva B | README.md:56 | -.205 neither | -.205 neither | yes |
| ZL3b eva no-fRos | README.md:56 | -.247 off | -.247 off | yes |
| ZL3b runs A | README.md:57 | -.276 off | -.276 off | yes |
| ZL3b runs B | README.md:57 | -.160 natural | -.160 natural | yes |
| ZL3b runs no-fRos | README.md:57 | -.210 neither | -.210 neither | yes |
| IT2a eva A | README.md:58 | -.240 neither | -.240 neither | yes |
| IT2a eva B | README.md:58 | -.203 neither | -.203 neither | yes |
| IT2a eva no-fRos | README.md:58 | -.227 off | -.227 off | yes |
| IT2a runs A | README.md:59 | -.203 neither | -.203 neither | yes |
| IT2a runs B | README.md:59 | -.162 natural | -.162 natural | yes |
| IT2a runs no-fRos | README.md:59 | -.190 neither | -.190 neither | yes |
| F1021 verdict | findings.csv:1022 | undecided | undecided | yes |
| F1021 ZL3b eva b | findings.csv:1022 | -.247 | -.247 | yes |
| F1021 IT2a eva b | findings.csv:1022 | -.227 | -.227 | yes |
| F1021 ZL3b runs b | findings.csv:1022 | -.210 | -.210 | yes |
| F1021 IT2a runs b | findings.csv:1022 | -.190 | -.190 | yes |
| F1021 se | findings.csv:1022 | se .027, .023, .029 and .025 | se .027, .023, .029 and .025 | yes |
| F1021 ZL3b eva types with 3, 4, 5+ | findings.csv:1022 | 1,877, 287, 13 | 1,877, 287, 13 | yes |
| F1021 ZL3b runs types with 3, 4, 5+ | findings.csv:1022 | 1,877, 287, 13 | 1,877, 287, 13 | yes |
| F1021 IT2a eva types with 3, 4, 5+ | findings.csv:1022 | 1,931, 276, 10 | 1,931, 276, 10 | yes |
| F1021 IT2a runs types with 3, 4, 5+ | findings.csv:1022 | 1,931, 276, 10 | 1,931, 276, 10 | yes |
| F1021 missing margin | findings.csv:1022 | under .0001 | under .0001 | yes |
| F1021 lowest Bible b | findings.csv:1022 | below every Bible stretch (-.165) | below every Bible stretch (-.165) | yes |
| F1021 order-2 chains | findings.csv:1022 | below all 20 order-2 chains | below all 20 order-2 chains | yes |
| F1021 Timm range (T932 file) | findings.csv:1022 | -.30 to -.10 | -.30 to -.10 | yes |
| F1021 Naibbe b | findings.csv:1022 | -.46 | -.46 | yes |
| F1021 gate Bibles natural-like | findings.csv:1022 | 71.7% | 71.7% | yes |
| F1021 gate Bibles off | findings.csv:1022 | 1.3% | 1.3% | yes |
| F1021 gate Naibbe off | findings.csv:1022 | 100% | 100% | yes |
| F1021 gate order-1 chain | findings.csv:1022 | 2.8% | 2.8% | yes |
| F1021 gate order-1 texts | findings.csv:1022 | over 20 texts | over 20 texts | yes |
| Naibbe second stretch words | plan.md:42 | 20,886 | 20,886 | yes |
| Bible languages | plan.md:41 | 19 languages | 19 languages | yes |
| words per stretch | plan.md:41 | 23,039 | 23,039 | yes |

## Commands

`scripts/t1200_run.sh ~/Source/voynich-log/dl ~/Source/voynich-research`, then
`python -I -B scripts/t1200_compare.py` with the same two paths. Plan: [plan.md](plan.md).

| Command | Exit |
|---|---|
| `t933_run.py DL REPO results/t1200/replay gate` | 0 |
| `t933_run.py DL REPO results/t1200/replay score` | 0 |
| `t933_run.py DL REPO results/t1200/replay beside` | 0 |
| `t1200_compare.py DL REPO` | 0 |

`python` is 3.14.10 with numpy 2.5.5, at nice -n 10 with one BLAS thread. The run took 14 s. `DL` is
`~/Source/voynich-log/dl` and `REPO` is `~/Source/voynich-research`. No script was patched. The runner copied
`plan.md` and `plan.sha256` from `results/t933/` into the replay folder. No replayed file is over 100 kB, so all are
committed. The solver is not called.
