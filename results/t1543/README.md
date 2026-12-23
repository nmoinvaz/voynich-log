## T1543: recount of T286 (near-the-pen copying scribe)

**Verdict: supported.** Under T286's draw, all 18 table rows of results/t286.md come out identical,
and all 43 deciding checks pass. Fit L 60, v .8; recovery control and drift control PASS.

Two limits on that:

- The "drift matched" call depends on the random draw. The plan's draw (geometric distance, mean
  exactly L) also follows the stated rule. It gives the same fit and recovery, but the curve bar
  passes in 1 of 3 test seeds, so the call does not follow.
- Test seed 12's S79 miss count depends on PYTHONHASHSEED, which T286 did not fix.

| Test seeds 12, 13, 14 | T286 | T286's draw | Plan's draw |
|---|---|---|---|
| Page style (Voynich 5.71) | 4.13, 4.93, 5.30 | 4.13, 4.93, 5.30 | 4.97, 4.70, 7.04 |
| Rise 384 -> 6144 (+.25) | +.23, +.36, +.19 | +.23, +.36, +.19 | +.30, +.20, +.54 |
| Seeds passing style, rise, curve | 2, 2, 2 | 2, 2, 2 | 3, 2, 1 |
| S79 misses, hash seed 0 | 9, 10, 9 | 10, 10, 9 | 9, 9, 10 |
| S79 misses, hash seeds 2, 3, 4 | | 9, 10, 9 | 9, 9, 10 |

The one failing check in checks.csv is not deciding: results/t286.md:26 gives 9 misses for seed 12,
and hash seeds 0 and 1 give 10. `batterie.sens` walks a set, so `sens_ordre_des_mots_ecart` ranges
over .1407 to .1438 against a lower bound of .1414. "9-10 of 13 break" holds either way.

checks_independent.csv holds the first counts (plan's draw): 5 of 334 fail. Two are deciding
(curve bar and call, results/t286.md:26). Three are medians in grid cells
(results/t286.md:14, :16).

### Unstated steps

unstated.csv lists them. Only the draw changes a generated text:

| Step | T286 | Plan |
|---|---|---|
| Distance of an in-page copy | `int(r.expovariate(1 / L))`, mean about L + .5 | geometric, mean L |

### Text slip

findings.csv:289 (F288) says the scribe matches "on held-out seeds" and then quotes "the whole curve"
from seed 11, which is the fit seed. The rule tests only D at 24, 384 and 6,144, in 2 of 3 held-out
seeds. Seed 12 misses at 6,144 (1.58 vs 1.69).

### Commands

From the repo root. The research checkout is at commit 816e49d; its ZL3b-n.txt is byte-identical to
dl/ivtff/ZL3b-n.txt. Python 3.14.10 on macmini.

| Command | Exit |
|---|---|
| `scripts/t1543_run.sh ~/Source/voynich-research results/t1543` | 0 |
| `scripts/t1543_run.sh ~/Source/voynich-research results/t1543/judged --t286` | 0 |
| `python3.14 -I -B scripts/t1543_check.py results/t286.md results/t1543/judged results/t1543/checks.csv` | 0 |
| `python3.14 -I -B scripts/t1543_check.py results/t286.md results/t1543 results/t1543/checks_independent.csv` | 0 |

Both runs were done twice; report.md, counts.json and the five measures files compare equal with cmp.
One run takes about 2 minutes.

The run script uses `env -i PYTHONHASHSEED=n python3.14 -B -P -s`, not `-I`, which ignores the hash
seed. It was run on macmini, not the runner the issue names.

### Independence

- Before the first counts were pushed: t286_near_pen.py, t285 scripts and T286 logs were not
  opened or run. I do not remember T286's code from an earlier task.
- Read beyond the brief, before the plan: findings rows F282 and F287, and task rows T281, T282, T287
  and T304. T287 gives T286's mean misses (9.3). T304 says T287's scribe takes a random
  previous-page position.
- Shared code read: the S79 files, mx.py, vx.py, t275_scalefree.py, t280_s79_pages.py, and the parts
  of t253_pages.py, t254_page_offset.py and t255_e_habit.py behind `row`. A few lines of
  datatypes_screen.py and song_check.py were printed to load them.
- T286 imports vx.py through mx.py. Its shared imports also load older scripts (t042, t062, t063,
  t177_183 and others) that earlier runner sessions handled. None is a T111, T397/T395 or T641/T632
  script.
