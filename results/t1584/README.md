# T1584: do the rho calls change when tied ranks are averaged?

**Verdict: supported.** No call crosses its bar under average ranks.

All nine producers reproduce their logged files byte for byte with the original ranks, under the
loader as logged (letters inside `{...}` deleted in `vx.py`). No reproduction fails (checks.csv).

## Calls

| Finding | Producer | Call as logged | Call, average ranks | What moves |
|---|---|---|---|---|
| F056 | T063 | undecided | undecided | nothing; no ties under this loader |
| F062 | T066 | supported | supported | A +.46 to +.47; language maximum stays +.09 |
| F073 | T075 | control-failed | control-failed | positive control -.04 to +.05 (needs .2) |
| F074 | T076 | control-failed | control-failed | positive control -.61 to -.03 (needs .2) |
| F075 | T077 | control-failed | control-failed | nothing; no ties |
| F085 | T087 | refuted | refuted | nothing; no ties |
| F088 | T091 | refuted | refuted | partial rho +.13 to +.14, p .854 to .868 |
| F094 | T097 | supported | supported | chant word +.94 unchanged |
| F100 | T103 | supported | supported | Latin syllables +.14 to +.25 |

The calls are the same under the committed loader, with either ranking.

## One value changes side

T103 Latin syllables move from +.14 to +.25, over the .15 line. The call does not depend on it. The
.15 line applies only if all three re-cut texts stay under it, and random re-cuts and 4-letter
blocks are +.99 under both rankings. The random re-cut alone settles the call (bar .40).

F100's text quotes "syllables +0.14". Under average ranks it is +.25.

## Numbers that move inside findings

| Finding | Quantity | Logged | Average ranks |
|---|---|---:|---:|
| F062 | language range, low end | -.18 | -.06 |
| F062, F094 | Timm | +.12 | +.16 |
| F062, F094 | Voynich A | +.46 | +.47 |
| F073 | Voynich A difference | -.03 | -.06 |
| F073 | Voynich B difference | +.06 | -.07 |
| F073 | Latin negative control difference | -1.54 | -.89 |
| F073 | Voynich rho with mid-line d and s | .55 to .81 | .74 to .86 |
| F074 | Voynich A difference | -.24 | -.09 |
| F074 | Voynich B difference | -.75 | -.42 |
| F074 | Latin negative control difference | -1.63 | undefined |
| F094 | chant neume | +.86 | +.87 |

F074's plain-Latin control has no rho with mid-line n once ties are averaged: every count in that
vector is tied. The logged -.94 came from the order of the ties, as T1437 noted. The call stands on
the positive control alone.

F084, F092, F093, F095 to F099 and F101 use no rank. Their cells are identical under both rankings.

## Checks on the swap

check.txt: on a vector with ties the original gives -.300 and the swapped spearman +.112. On a
vector without ties both give +.500. All eight importing producers resolve to the swapped module.
T063 runs inside that module. run.log counts the rank calls, and those with ties, for each run. No
call had unequal values within 1e-12 of each other, so exact float equality decides every tie.

Seeds 0 to 4 give identical output for every producer, reading and ranking. rows.csv is
byte-identical over two writes.

## Unstated steps

| Step | Convention taken |
|---|---|
| Tie rule | exactly equal values take their mean rank; spearman is then Pearson on those ranks |
| All-tied vector | rho is undefined (nan), and no bar on it counts as reached |
| Loader | braces deleted, as logged; `t086_087_line_shape.py` has its own loader, which still deletes them |
| Bibles argument | `dl/bible`; each producer's `setup` sets the same path |
| F085 rho bar | read in A and B; the gap bar (.3) fails in both, so rank cannot change the call |

plan.md was changed twice before the judged run: seeds 0 to 4 for every producer, and nan for an
all-tied vector. The second change came after the first average-rank run of T076 stopped on a
division by zero. It replaces `spearman` for that case only, in the average arm.

## Commands

From the worktree root, Python 3.14.7, one process at `nice -n 10`.

| Command | Exit |
|---|---:|
| `python3.14 -B -s scripts/t1584_all.py` | 0 |
| each of its 181 `t1584_run.py` calls, listed in run.log | 0 |
| `python3.14 -B -s scripts/t1584_rows.py`, twice | 0 |
| `cmp` of the two rows.csv | 0 |

One run alone:

    env PYTHONHASHSEED=K python3.14 -B -s scripts/t1584_run.py {logged|committed} {original|average} PRODUCER

raw/ holds the seed 0 output of each run. The other seeds are identical and not committed.

## Text slips

None found in the findings or result files covered here.
