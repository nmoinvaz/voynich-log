# T1530 · An independent recount of the weaker opening pairs holds

**Supported.** T698's values and its call reproduce. All 91 deciding rows pass, and all 10,098
supporting rows pass under the issue's rule (26 fail the plan's literal detection formula, below). Under T665's frozen gate list, H1, H7, H12 and H13 have power at 1.33 times
expectation and none has a BH excess pair.

| Text | Eligible | Powered, T698 | Powered, recount | O/E >= 1.33 | Of those powered | BH excess |
|---|---:|---:|---:|---:|---:|---:|
| H1 | 132 | 36 | 36 | 2 | 0 | 0 |
| H7 | 132 | 30 | 30 | 2 | 0 | 0 |
| H12 | 132 | 26 | 26 | 4 | 0 | 0 |
| H13 | 132 | 34 | 34 | 2 | 0 | 0 |

The other six texts are set aside with the same powered counts (F1 8, D3 1, H3 0, H4 7, H5 6,
H11 12). ZL3b has 23 powered pairs, including all five weaker Voynich pairs at 20/20. Line
counts, expectations, targets, maxima, analytic p values and observed counts match to the last
printed digit. Detections differ by at most 4 of 20, within tolerance.

The recount covers only what T698 covers. All four passing texts are Middle Dutch from one
collection, and pairs with small expected counts stay untested.

## First pass

The [first pass](blind.txt), pushed before reading any reviewed script, already gave the four
passing texts, no BH excess and ten pairs at 1.33. It failed 5 deciding rows
([checks_blind.csv](checks_blind.csv)): the ZL3b eligible and feasible counts and three counts of
pairs with target p <= .05 (F1, D3, H3). All came from loader steps the plan and reports leave
unstated. The [unstated steps](unstated.csv) were then read from the code and adopted. The final
loader reproduces every row of T652's line table and T665's class counts.

**Detection tolerance.** [plan.md](plan.md) writes it as 4*sqrt(2*pbar(1-pbar)/20) + 0.5. That SE
is of a proportion, while the difference and the 0.5 are counts out of 20. The checker multiplies
the SE by 20, which is the issue's 4 SE rule in counts. Read literally, the formula is stricter:
26 supporting per-pair detection rows fail it, the largest being ZL3b t>s (0 against 4) and
H1 h>s (1 against 5). No deciding row fails under either reading.

The tolerances in [plan.md](plan.md) were not changed. The checker was edited once after the final
run, to read "unreachable" in T698's gate table as the same value as "-" (6 supporting rows).

## Read before counting

results/t698/, results/t665/, the plans and reports of T632, T637, T641, T643, T644, T652 and
T658, the two task rows and F787. Of the reviewed scripts and their imports, only the opening
docstrings of the t637, t641, t643, t644, t652, t658, t665 and t698 files were printed. The
loader was first compared with T652's and T665's line and class tables.

## Commands

Python 3 standard library, one process at nice 10, each full count about 200 s. All exited 0.
Two runs of the count and of the checker were byte-identical.

```sh
nice -n 10 python3 -B scripts/t1530_count.py ~/Source/voynich-log/dl results/t1530/run > results/t1530/run.txt
nice -n 10 python3 -B scripts/t1530_check.py . results/t1530/run results/t1530/checks.csv
nice -n 10 python3 -B scripts/t1530_count.py ~/Source/voynich-log/dl <scratch>/braces --braces delete ZL3b
```

The first pass used the scripts at commit f35d4e5c. A pair whose own p at target exceeds .05
cannot pass BH, so it gets 0 detections without sampling.

## Text slip

The T698 row (tasks.csv:699) calls 1.33 the median of five Voynich pair sizes. T658's ratios for
y>o, y>d, o>q, d>q and s>q are 1.272, 1.280, 1.392, 1.361 and 1.260 in ZL3b, median 1.280
(GC2a 1.308, IT2a 1.294). 1.33 is close to the midpoint of their range. The plant size is
unaffected, but a plant at the median would be weaker than the one tested.
