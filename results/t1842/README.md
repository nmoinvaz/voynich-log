**Verdict: supported**

# T1842: the window's controls with the space-aware decipherer

96 of the window's 120 cells have power, against the 90 the gate asks for. 34 of 40 noisy controls pass .80, where none
did under gibbs_t1818 (F1922). The forecast's most likely range was 72 to 90 cells (12 to 15 pairs), so the result is
above it. It is inside the forecast's outer range of 8 to 18 pairs.

Plan: [plan.md](plan.md), rule 3. Forecast: [t1842_forecast.md](../t1842_forecast.md). No decoy or manuscript problem
was solved.

![Each control's accuracy by letter model](t1842.svg)

## Deciding values

| Value | Result | Bar |
|---|---:|---:|
| cells with power | 96 | at least 90 |
| letter model and key pairs with power | 16 of 20 | 15 of 20 |
| clean controls passing | 38 of 40 | |
| noisy controls passing | 34 of 40 | |
| highest noisy control | .886 | |
| recomputed accuracy mismatches | 0 | 0 |

A control passes at .80 of its letters. A pair has power when all four of its controls pass.

| Letter model | Key | A | B | A noisy | B noisy | Power |
|---|---|---:|---:|---:|---:|---|
| latin | one | .926 | .937 | .845 | .880 | yes |
| latin | two | .926 | .937 | .845 | .880 | yes |
| herbal | one | .911 | .934 | .842 | .863 | yes |
| herbal | two | .911 | .934 | .842 | .863 | yes |
| italian | one | .916 | .937 | .842 | .883 | yes |
| italian | two | .916 | .937 | .842 | .885 | yes |
| german | one | .932 | .946 | .861 | .886 | yes |
| german | two | .932 | .946 | .861 | .886 | yes |
| czech | one | .908 | .935 | .829 | .873 | yes |
| czech | two | .908 | .935 | .829 | .873 | yes |
| french | one | .927 | .945 | .846 | .203 | no |
| french | two | .927 | .945 | .846 | .203 | no |
| spanish | one | .924 | .930 | .860 | .870 | yes |
| spanish | two | .924 | .930 | .860 | .870 | yes |
| greek | one | .915 | .929 | .845 | .859 | yes |
| greek | two | .915 | .932 | .845 | .859 | yes |
| hebrew | one | .896 | .138 | .328 | .252 | no |
| hebrew | two | .896 | .138 | .328 | .252 | no |
| coptic | one | .919 | .937 | .848 | .868 | yes |
| coptic | two | .919 | .937 | .848 | .868 | yes |

Values per run are in [controls.csv](controls.csv), per pair in [power.csv](power.csv).

## Against the forecast

* The forecast's strongest competitor predicted power for European letter models at most, 14 pairs or 84 cells. Greek
  and coptic also have power, so that prediction failed.
* Part A noisy controls were forecast to carry most of the risk. Outside hebrew all of them pass, at .829 or higher.
* Hebrew B clean failed (.138), as it did under gibbs_t1818 (.148).

## Wall time

From each sprite's earliest shard start to its latest shard end, 2026-12-26 to 27 UTC.

| Sprite | Shards | Runs | Start | End | Wall time |
|---|---|---:|---|---|---:|
| voynich-sprite1 | 1 to 4 | 20 | 19:53:20 | 01:11:24 | 5 h 18 min |
| voynich-sprite2 | 5 to 8 | 22 | 19:53:22 | 01:42:46 | 5 h 49 min |
| voynich-sprite3 | 9 to 11 | 16 | 19:53:24 | 03:14:55 | 7 h 22 min |
| voynich-sprite4 | 12 to 15 | 22 | 19:53:25 | 01:25:09 | 5 h 32 min |

## Commands

`<rsh>` is the remote shell rsync uses to reach a sprite. The runs were staged and launched before the watching session started, with `t1842_fleet.py problems`, `kit` and
`launch`. Their exit codes were not recorded here. The problem hashes are in [problems.sha256](problems.sha256).

| Command (from the repo root) | Exit |
|---|---:|
| `python3.14 -B -s scripts/t1842_fleet.py launch voynich-spriteN --status` (N = 1 to 4) | 0 |
| `SPRITE_RSH=<rsh> python3.14 -B -s scripts/t1842_fleet.py collect voynich-sprite1 voynich-sprite2 voynich-sprite3 voynich-sprite4` | 0 |
| `PYTHONHASHSEED=0 python3.14 -B -s scripts/t1842_score.py ~/Source/voynich-log/dl results/t1842` | 0 |
| `PYTHONHASHSEED=0 python3.14 -B -s scripts/t1842_graph.py` | 0 |

Collect found 80 finished runs (160 files), all matching the sprites' hashes. A second run of the scorer wrote
byte-identical files.

## What went wrong

* French B noisy read .203 under both keys, which costs french both pairs (12 cells). Whether another of its 24
  restarts read it was not examined.
* Three of hebrew's four controls fail under both keys.
* Key two is close to a repeat of key one: 38 of the 40 controls have equal accuracy, and the other two differ by at
  most .004. The 16 pairs are therefore 8 letter models counted twice, not 16 independent results. The plan counts
  pairs, so the verdict stands.
* The keepers for voynich-sprite2 and voynich-sprite4 each lost the line once, near 01:19 UTC. Each shard log holds one
  start line, so no shard restarted, and all finished.
