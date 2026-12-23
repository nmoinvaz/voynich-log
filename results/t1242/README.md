# T1242 · Does T822 reproduce on a replay of its own scripts?

**Supported.** T822's scripts, rerun unchanged on the current data, give 76 of 76 files byte-identical
to `results/t822/`. Every number in F913 and in T822's tables is reproduced. All five calls are `holds`.

[Issue 845](https://github.com/nmoinvaz/voynich-log/issues/845) · [Plan](plan.md) · [File comparison](compare.csv) ·
[Replayed files](replay/) · [Large-file digests](replay/texts.sha256)

## Compared numbers

`V0` is ZL3b as published. `V1` takes the second branch of all 817 bracketed groups. "Logged" is F913
or `results/t822/README.md`.

| Item | Logged | Replayed | Match |
|---|---|---|:-:|
| Bracketed groups, V1 input digest | 817, `3258d917…` | 817, `3258d917…` | yes |
| F296 quire ends, exact and one-edit, V0 and V1 | 0/17 | 0/17 | yes |
| F296 next page, exact and one-edit, V0 and V1 | 5/225, 25/225 | 5/225, 25/225 | yes |
| F296 random page V0 | 45/4457, 286/4457 | 45/4457, 286/4457 | yes |
| F296 random page V1 | 46/4457, 289/4457 | 46/4457, 289/4457 | yes |
| F296 next over random, V0 | 2.20, 1.73 | 2.20, 1.73 | yes |
| F296 next over random, V1 | 2.15, 1.71 | 2.15, 1.71 | yes |
| F373 verdicts, V0 and V1 | AH end undecided, nine refuted | same | yes |
| F373 B B end top-three share, V0 to V1 | 12% to 11% | 12% to 11% | yes |
| F763 ZL later edges, V0 and V1 | 624, 620 | 624, 620 | yes |
| F763 ZL raw share, p, V0 | .0417, .365 | .0417, .365 | yes |
| F763 ZL raw share, p, V1 | .0419, .355 | .0419, .355 | yes |
| F763 ZL excess share, p, V0 | .0358, .260 | .0358, .260 | yes |
| F763 ZL excess share, p, V1 | .0364, .217 | .0364, .217 | yes |
| F763 controls, clean and plant, three readings | 0/20, 20/20 | 0/20, 20/20 | yes |
| F874 ZL excess, p, V0 (bar .0125) | +.0282, .0434 | +.0282, .0434 | yes |
| F874 ZL excess, p, V1 | +.0288, .0413 | +.0288, .0413 | yes |
| F874 IT2a excess, p, V0 and V1 (bar .05) | +.0328, .0246 | +.0328, .0246 | yes |
| F874 ZL gate false sets, V0, V1 | 1/20, 0/20 | 1/20, 0/20 | yes |
| F874 IT2a gate false sets | 4/20, untestable | 4/20, untestable | yes |
| F874 ZL 400-set false alarms, V0 to V1 | 5 to 2 | 5 to 2 | yes |
| F880 ZL excess, sets a, b, c, V0 | +.0282, +.0228, +.0145 | +.0282, +.0228, +.0145 | yes |
| F880 ZL p, V0 | .043, .088, .200 | .043, .088, .200 | yes |
| F880 ZL excess, V1 | +.0288, +.0243, +.0162 | +.0288, +.0243, +.0162 | yes |
| F880 ZL p, V1 | .041, .076, .173 | .041, .076, .173 | yes |
| T658 edge counts for the seven pairs, V0 | 63, 52, 130, 119, 94, 114, 75 | 63, 52, 130, 119, 94, 114, 75 | yes |
| T658 edge counts, V1 | 62, 51, 132, 118, 94, 111, 75 | 62, 51, 132, 118, 94, 111, 75 | yes |
| 1,000 draws, T679 clean and plant, both variants | 0, 1000 | 0, 1000 | yes |
| 1,000 draws, ZL gate false sets, V0 a, b, c | 10, 10, 12 | 10, 10, 12 | yes |
| 1,000 draws, ZL gate false sets, V1 a, b, c | 9, 12, 15 | 9, 12, 15 | yes |
| 1,000 draws, ZL set c plant, V0, V1 | 867, 947 | 867, 947 | yes |
| 1,000 draws, IT2a false sets a, b, c | 55, 65, 62 | 55, 65, 62 | yes |

No text slip found: F913 rounds as T822's own files do.

## What ran

One process, `nice -n 10`, one thread, `PYTHONHASHSEED=0`, Python 3.14 with numpy.

| Command | Exit |
|---|---|
| `bash scripts/t1242_replay.sh /private/tmp/claude-501/t1242/work` (12 steps on V0 and on V1, V1 companions except T679) | 0, every step 0 |
| `bash scripts/t1242_companions.sh /private/tmp/claude-501/t1242/work` (remaining companions) | 0, every step 0 |
| `python scripts/t1242_t822_collect.py WORK WORK` | 0 |
| `python3 -I -B scripts/t1242_compare.py` | 0 |

Copies of T822's scripts:

* `scripts/t1242_t822_run.sh`: worktree path changed, lanes run one at a time instead of three at once.
* `scripts/t1242_t822_collect.py`: output folder `results/t1242/replay` instead of `results/t822`.

`t822_wrap.py` and the producers ran unedited.

## Differences and limits

* No replayed file differs from T822's.
* `companion/V0/t679_x1000.md` and `companion/V1/t679_x1000.md` are over 100 kB and not committed.
  Their digests are in `replay/texts.sha256` and equal T822's committed copies.
* The collector's `rerun_V1_identical` flag is empty here, since both of its arguments are the same
  folder. The comparison of replayed V1 with committed V1 serves that purpose.
* The plan first declared a subset, on an estimate of 3 hours for everything. It was far too high.
  The rest ran afterwards under a dated addendum, and the full replay took about 40 minutes.
* Not replayed: T822's two probes that stopped before any score. No script for them is committed.
* A replay shows that the scripts give the same output. It does not test T807's choice of the five
  findings, or branch mixtures other than V1.
