# T1159: replay of T614 (issue #762)

Written before any run of the replay. The issue's rule is fixed and holds every condition.

## Commands

```sh
scripts/t1159_run.sh A WORK &     # lane A: control 1, then plants 0-100
scripts/t1159_run.sh B WORK &     # lane B: plants 100-200
scripts/t1159_run.sh combine WORK # after both lanes
scripts/t1159_run.sh score WORK   # confirms the script refuses to score hands
```

Two processes at most, each under `nice -n 10`. Each call runs, unchanged:

```sh
python3.14 -I -B -u scripts/t614_practice_perm.py \
  ~/Source/voynich-research ~/Source/voynich-log/dl/bible WORK ~/Source/voynich-log/dl \
  results/t1159/replay MODE [ARGS]
```

The script's own usage is `REPO BIBLES WORK DL OUTDIR MODE [ARGS]`. The modes and chunking follow T614's committed
outputs: `ctl1`, then `plant LO HI` for LO in 0, 25, ..., 175 (HI = LO + 25), then `combine`. The seeds (614, 614001,
6000+i, 614100+i) are in the script. T614's result files carry no command line; the chunk size comes from its file names
(`plant_0_25.json` ...) and the log names (`log_ctl1_.txt`, `log_plant_LO.txt`) are reused so each log can be cmp'd.

No path fix, worker limit, wrapper or patched copy is needed. Python 3.14.x, standard library only. No solver is
called, so no build (last solver commit on origin/main: 73d38a1c). `VOYNICH_APPROX` is unset.

`score` and `final` refuse to run when `controls.json` says a control failed. T614's controls.json says control 2
failed, so `score` is run once only to confirm it exits with "controls failed: not scoring". `final` and
`t614_graph.py` need scored output and are not run, as in T614.

## Expected run time

Timed `plant 0 1` (one planted trend, 301 scoring passes) on this machine under `nice -n 10`: 9.2 s of wall time, with
the machine busy (load average about 13). It reproduced the old line `0 rho +0.16 p 0.256`.

| Step | Estimate |
|---|---|
| 200 plants x 9.2 s | about 31 min of one process |
| control 1 (about 2,200 passes, about 7 plants' worth) | about 1 min |
| fast-vs-gates check (every real block of three hands) | under 1 min |

Full replay is about 33 min of one process, about 17 min with the two lanes. This is under 1 hour, so no subset.

## What is compared

All of it is decisive, because every stored number is a Spearman rho (rank based) or a permutation p built from them:

* `ctl1.json`: every value (200 shuffle rhos and p's, `share_p_lt_05`, `pool_sd`, `pool_q95`, `max_fast_vs_gates`).
* `plant_LO_HI.json` (8 files): every plant's rho and p.
* `controls.json` and `controls.md`: every number.
* The nine log files, line by line.
* Findings row F712: 6.0%, 49.5%, bar 80%, rho SD 0.23, 95th percentile +0.38, planted rho median +.40, 5-95% +.13 to +.58.
  The row's "p < .05 in 6.0%" and "49.5% of 200 plants" are the decisive ones.
* The row's smoke-test rho (-.14) and "T600's 1,000-word blocks gave +.62" come from other runs and are not replayed.
  They are listed in the README as quoted, not compared.

Byte identity is expected for the JSON and log files. `fast_edge` builds its symbol ids from a `set`, so its float sums
can change in the last digit with the hash seed. Nothing stored depends on those digits except through ranks (rho)
and counts (p), so a last-digit change would not move a stored value unless two block edges were within rounding of
each other. If a file differs, the README gives the first differing value and the cause.

The script does not import `scripts/t156_161.py` and computes no drift rho or p, so the hash-seed exception for drift
does not apply.

Files over 100 kB are not expected; the largest output is `ctl1.json` at about 11 kB. No generated texts, so no
`texts.sha256` is needed.

## Verdict rule (from the issue)

* Supported if every decisive number above reproduces exactly (or the files are byte-identical).
* Refuted if a decisive number differs, with file:line of both values and the cause if found.
* Undecided if a script cannot run, with what is missing.

## Inputs

| File | sha256 |
|---|---|
| voynich-research `voynich_20261028/data/ZL3b-n.txt` | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| `dl/ivtff/ZL3b-n.txt` | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |

Replay base: origin/main 2616d82c. Scripts used: `t614_practice_perm.py`, `t600_practice_hand.py`, `t459_hands.py`,
`t130_133.py`, `gates.py`, `vx.py` as committed there (T614's commit ab1319d6 for the first; the helpers may have
later commits, which the README lists with their `git log` hashes).
