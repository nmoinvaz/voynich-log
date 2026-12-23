# T1195: replay of T859

**Verdict: supported.** T859's numbers reproduce on a replay of its committed scripts. Every scored file and log is byte-identical to T859's. The full replay ran, with no subset.

The one file that differs is `determinism.csv`. No T859 script writes it; the replay wrapper does, with CRLF line ends where T859's copy has LF. It is identical with the CRs removed.

One number differs from T859's text, not from its data. The README and F945 say no language mean is above 0. Albanian's is +.0018, in the replayed control files and therefore in T859's identical ones. T884 (F970) already records this correction. T859's control-failed verdict does not rest on it.

## Compared numbers

| source | item | T859 | replay | result |
|---|---|---|---|---|
| README | permutation null sd, A / B | .056 / .041 | .056 / .041 | same |
| README | interval sd, A / B | .068 / .048 | .068 / .048 | same |
| README | plant-law per cell | 990, 981, 976, 981 | 990, 981, 976, 981 | same |
| README | plant-reverse per cell | 993, 988, 980, 969 | 993, 988, 980, 969 | same |
| README | scramble supported/reversed per cell | 2/4, 5/8, 1/1, 5/2 | 2/4, 5/8, 1/1, 5/2 | same |
| README | refuted band reached, of 200 | 185, 200, 194, 200 | 185, 200, 194, 200 | same |
| README, F945 | swap exact, all four cells | pass | pass | same |
| README, F945 | natural stretches called supported, of 190 | 0 | 0 | same |
| README, F945 | bar for supported stretches | 152 | 152 | same |
| README, F945 | permuted false supported / reversed, of 1,900 | 4 / 4 | 4 / 4 | same |
| README, F945 | permuted plus reverse plant, of 1,000 | 979 | 979 | same |
| README, F945 | Bible median rho_c | -.090 | -.090 | same |
| README | refuted bound | +.20 | +.20 | same |
| README | size A: stretches | 95 | 95 | same |
| README, F945 | size A: median rho_c | -.106 | -.106 | same |
| README | size A: min | -.338 | -.338 | same |
| README | size A: max | .104 | .104 | same |
| README | size A: rho_c > 0 | 9 | 9 | same |
| README | size A: called reversed | 29 | 29 | same |
| README | size B: stretches | 95 | 95 | same |
| README, F945 | size B: median rho_c | -.072 | -.072 | same |
| README | size B: min | -.233 | -.233 | same |
| README | size B: max | .091 | .091 | same |
| README | size B: rho_c > 0 | 22 | 22 | same |
| README | size B: called reversed | 19 | 19 | same |
| F945 | stretches called reversed | 48 | 48 | same |
| README | lowest language mean | -.18 Spanish | -.18 Spanish | same |
| README | highest language mean | 0 Albanian | 0 Albanian | same |
| README, F945 | language means above 0 | 0 | 1 | DIFFERS |
| F945 | plant-law range | 976 to 990 | 976 to 990 | same |
| F945 | plant-reverse range | 969 to 993 | 969 to 993 | same |
| F945 | largest scramble count | 8 | 8 | same |

## Compared files

| file in `results/t859/` | result |
|---|---|
| `nullsd.csv` | identical |
| `gates.csv` | identical |
| `controls.csv` | identical |
| `determinism.csv` | DIFFERS |
| `control.svg` | identical |
| `gates_IT2a-A.csv` | identical |
| `gates_IT2a-B.csv` | identical |
| `gates_ZL3b-A.csv` | identical |
| `gates_ZL3b-B.csv` | identical |
| `controls_part0of4.csv` | identical |
| `controls_part1of4.csv` | identical |
| `controls_part2of4.csv` | identical |
| `controls_part3of4.csv` | identical |
| `logs/nullsd.log` | identical |
| `logs/gates0.log` | identical |
| `logs/gates1.log` | identical |
| `logs/gates2.log` | identical |
| `logs/gates3.log` | identical |
| `logs/gates_ref0.log` | identical |
| `logs/gates_ref1.log` | identical |
| `logs/gates_ref2.log` | identical |
| `logs/gates_ref3.log` | identical |
| `logs/controls0.log` | identical |
| `logs/controls1.log` | identical |
| `logs/controls2.log` | identical |
| `logs/controls3.log` | identical |

The pre-fix outputs in `logs/` came from code that was not committed. Their rows that the calibration fix does not touch match: 3,000 law, reverse and scramble rows per cell in `ref_first/`, and 29 rows of `gates_first_merge.csv`. Their refuted rows were not replayed.

## Commands and exit codes

`scripts/t1195_run.sh`, at most two processes at nice 10, Python 3.14.10, numpy 2.5.5. `score` exits 1 as expected: it refuses on the failed positive control, so no manuscript rho_c was computed.

```
0  reader  python -I -B scripts/t859_surprisal.py ~/Source/voynich-research ~/Source/voynich-log/dl results/t1195/replay reader
0  nullsd  python -I -B scripts/t859_surprisal.py ~/Source/voynich-research ~/Source/voynich-log/dl results/t1195/replay nullsd
0  gates0  python -I -B scripts/t859_surprisal.py ~/Source/voynich-research ~/Source/voynich-log/dl results/t1195/replay gates 0
0  gates1  python -I -B scripts/t859_surprisal.py ~/Source/voynich-research ~/Source/voynich-log/dl results/t1195/replay gates 1
0  gates2  python -I -B scripts/t859_surprisal.py ~/Source/voynich-research ~/Source/voynich-log/dl results/t1195/replay gates 2
0  gates3  python -I -B scripts/t859_surprisal.py ~/Source/voynich-research ~/Source/voynich-log/dl results/t1195/replay gates 3
0  gates_ref0  python -I -B scripts/t859_surprisal.py ~/Source/voynich-research ~/Source/voynich-log/dl results/t1195/replay gates 0:ref
0  gates_ref1  python -I -B scripts/t859_surprisal.py ~/Source/voynich-research ~/Source/voynich-log/dl results/t1195/replay gates 1:ref
0  gates_ref2  python -I -B scripts/t859_surprisal.py ~/Source/voynich-research ~/Source/voynich-log/dl results/t1195/replay gates 2:ref
0  gates_ref3  python -I -B scripts/t859_surprisal.py ~/Source/voynich-research ~/Source/voynich-log/dl results/t1195/replay gates 3:ref
0  controls0  python -I -B scripts/t859_surprisal.py ~/Source/voynich-research ~/Source/voynich-log/dl results/t1195/replay controls 0/4
0  controls1  python -I -B scripts/t859_surprisal.py ~/Source/voynich-research ~/Source/voynich-log/dl results/t1195/replay controls 1/4
0  controls2  python -I -B scripts/t859_surprisal.py ~/Source/voynich-research ~/Source/voynich-log/dl results/t1195/replay controls 2/4
0  controls3  python -I -B scripts/t859_surprisal.py ~/Source/voynich-research ~/Source/voynich-log/dl results/t1195/replay controls 3/4
0  det_controls  python -I -B scripts/t859_surprisal.py ~/Source/voynich-research ~/Source/voynich-log/dl results/t1195/replay/det controls 0/4
0  det_gates  python -I -B scripts/t859_surprisal.py ~/Source/voynich-research ~/Source/voynich-log/dl results/t1195/replay/det gates 0
0  merge  python -I -B scripts/t859_surprisal.py ~/Source/voynich-research ~/Source/voynich-log/dl results/t1195/replay merge
1  score  python -I -B scripts/t859_surprisal.py ~/Source/voynich-research ~/Source/voynich-log/dl results/t1195/replay score
0  graph  python -I -B scripts/t1195_graph.py
```

Then `python -I -B scripts/t1195_compare.py`, exit 0. Its first run flagged the two null sd rows because it wrote `0.056` where the README has `.056`; the format was fixed and it was run again.

The replayed `gates_*.csv` are over 100 kB and are not committed. Their sha256 are in `replay/texts.sha256` and `files.csv`.
