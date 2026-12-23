# T1159: replay of T614 (issue #762)

## Verdict: supported

T614's committed script, run unchanged on the current data with its own seeds, reproduces every decisive number.
All 20 compared files are byte-identical to `results/t614/`, all 1,019 JSON values are equal, and every number
quoted in finding F712 matches. The replay is the full scope (200 plants, no subset). It confirms T614's result
as logged: control 1 passes (6.0%), control 2 fails (49.5%, bar 80%), so the hands are not scored.

## Compared numbers

F712 and `controls.md` (full tables: `compare.csv` has all 1,019 values, `files.csv` the file hashes, `quoted.md` this table):

| Number | T614 | Replay | Match |
|---|---|---|---|
| Control 1: p < .05 in 200 page shuffles of hand 1 (bar 2-8%) | 6.0% | 6.0% | yes |
| Control 1: permuted rho SD | 0.23 (0.23069940384802867) | 0.23 (0.23069940384802867) | yes |
| Control 1: permuted rho 95th percentile | +0.38 (0.3819548872180451) | +0.38 (0.3819548872180451) | yes |
| Control 1 pass | true | true | yes |
| Control 2: p < .05 in 200 plants (bar 80%) | 49.5% | 49.5% | yes |
| Control 2: planted rho median | +0.40 (0.3969924812030075) | +0.40 (0.3969924812030075) | yes |
| Control 2: planted rho 5th percentile | +0.13 (0.1293233082706767) | +0.13 (0.1293233082706767) | yes |
| Control 2: planted rho 95th percentile | +0.58 (0.5759398496240602) | +0.58 (0.5759398496240602) | yes |
| Control 2 pass | false | false | yes |
| Both controls pass | false | false | yes |

Per file:

| File | Values compared | Differ | Byte-identical (cmp) |
|---|---|---|---|
| `ctl1.json` | 407 | 0 | yes |
| `controls.json` | 12 | 0 | yes |
| `plant_0_25.json` | 75 | 0 | yes |
| `plant_25_50.json` | 75 | 0 | yes |
| `plant_50_75.json` | 75 | 0 | yes |
| `plant_75_100.json` | 75 | 0 | yes |
| `plant_100_125.json` | 75 | 0 | yes |
| `plant_125_150.json` | 75 | 0 | yes |
| `plant_150_175.json` | 75 | 0 | yes |
| `plant_175_200.json` | 75 | 0 | yes |
| `controls.md` | whole file | 0 | yes |
| `log_ctl1_.txt` | whole file | 0 | yes |
| `log_plant_0.txt` | whole file | 0 | yes |
| `log_plant_25.txt` | whole file | 0 | yes |
| `log_plant_50.txt` | whole file | 0 | yes |
| `log_plant_75.txt` | whole file | 0 | yes |
| `log_plant_100.txt` | whole file | 0 | yes |
| `log_plant_125.txt` | whole file | 0 | yes |
| `log_plant_150.txt` | whole file | 0 | yes |
| `log_plant_175.txt` | whole file | 0 | yes |

Quoted in F712 but not replayed, as the plan said: hand 1's smoke-test rho (-.14, seen before the plan) and
"T600's 1,000-word blocks gave +.62" come from other runs. Neither is a number of T614's committed scripts.

`score 1` exits 1 with `controls failed: not scoring`, as in T614. `final` and `t614_graph.py` need scored
output and were not run. No graph is drawn: every replayed value equals the old one, so a plot would be a diagonal line.

## Commands and exit codes

All run from the worktree root, `nice -n 10`, `python3.14 -I -B -u` (Python 3.14.10, standard library only),
two lanes at once. `scripts/t1159_run.sh` wraps each call; `run_A.log`, `run_B.log`, `run_combine.log` and
`run_score.log` hold the exit codes and wall times.

```sh
python3.14 -I -B -u scripts/t614_practice_perm.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible WORK ~/Source/voynich-log/dl results/t1159/replay MODE ARGS
```

| MODE ARGS | Lane | Exit | Wall time |
|---|---|---|---|
| ctl1 | A | 0 | 66 s |
| plant 0 25 | A | 0 | 224 s |
| plant 25 50 | A | 0 | 229 s |
| plant 50 75 | A | 0 | 233 s |
| plant 75 100 | A | 0 | 213 s |
| plant 100 125 | B | 0 | 236 s |
| plant 125 150 | B | 0 | 217 s |
| plant 150 175 | B | 0 | 232 s |
| plant 175 200 | B | 0 | 226 s |
| combine | after both | 0 | 0 s |
| score 1 | after both | 1 (expected refusal) | 0 s |

`python3.14 -I -B scripts/t1159_compare.py` exit 0: 20 files, 20 byte-identical; 1,019 values, 0 differ.

Total: 15 min of wall time on two lanes, against the 33 min of one process planned.

## Scripts and inputs

| Script | Last commit |
|---|---|
| `t614_practice_perm.py` | ab1319d6 |
| `t600_practice_hand.py` | 79bff175 |
| `t459_hands.py` | dead2980 |
| `t130_133.py`, `vx.py` | ad89c981 |
| `gates.py` | 56493e7d |

Written for this replay: `scripts/t1159_run.sh`, `scripts/t1159_compare.py`. No old script was changed; no path fix,
patched copy or worker limit was needed. No solver call (`git log -1 --format=%h -- solver`: 73d38a1c), no
`VOYNICH_APPROX`. Replay base origin/main 2616d82c. Input `ZL3b-n.txt`: sha256 bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc
(voynich-research and `dl/ivtff` copies are identical).

## Notes

* `log_combine_.txt` and `log_score_1.txt` have no T614 counterpart. The first equals `controls.md`.
* The script builds symbol ids from a `set`, so float sums can move in the last digit with the hash seed (`-I` leaves it
  random). Stored values are ranks and counts, so none moved. No drift rho or p is computed.
* No file over 100 kB; the largest is `ctl1.json` at about 11 kB, so no `texts.sha256`.
