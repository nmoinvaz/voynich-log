# T1160 · Replay of T520 (#763)

**Supported.** The four files emitted by the committed programs match byte for byte.
F594 stays **control-failed**. The test missed the required detection rate on
randomly chosen pages. This limits what the test can establish about scribes.
No actual hand comparison ran.

This is a replay using the original code and seeds. I previously screened this
population's page tags for T786. See the [frozen plan](plan.md) for input identity,
the timing decision and scope. No patch or argument rewrite was needed.

## File comparisons

[Every scalar and log line](comparisons.csv) appears beside the replay value.
JSON paths use zero-based indices. Log lines start at one. The comparator checks
bytes with `cmp` as well as comparing decoded fields.

| T520 file | Replay | Bytes each | Scalars or lines each | Differences |
|---|---|---:|---:|---:|
| [control.json](../t520/control.json) | [JSON](replay/control.json) | 52148 | 2512 | 0 |
| [control_v2.log](../t520/control_v2.log) | [log](replay/control_v2.log) | 1944 | 23 | 0 |
| [power.json](../t520/power.json) | [JSON](replay/power.json) | 229 | 20 | 0 |
| [power.log](../t520/power.log) | [log](replay/power.log) | 233 | 4 | 0 |

## F594

Entries below give both recorded and replayed counts of p < .01 in 20 trials.
The percentage is the chance of changing each eligible o to a. The primary
test uses both residuals. The a-only and slot columns were exploratory additions.
The raw column uses unadjusted rates.

| Change | File | Primary | a only | Slot | Raw |
|---:|---|---:|---:|---:|---:|
| 0% | control | 0 | 0 | 0 | 1 |
| 1% | control | 0 | 0 | 0 | 1 |
| 2% | control | 0 | 1 | 1 | 1 |
| 5% | control | 4 | 5 | 7 | 1 |
| 6% | power | 6 | 8 | 9 | 1 |
| 7% | power | 11 | 11 | 10 | 1 |
| 8% | power | 13 | 11 | 15 | 1 |
| 9% | power | 16 | 18 | 19 | 1 |
| 10% | control | 20 | 20 | 20 | 2 |
| 20% | control | 20 | 20 | 20 | 17 |

The primary first reaches the required count at 9% on the tested grid.
Trials reuse pages and relabelings. This grid does not establish a sharp
population threshold.

| Family | Unplanted p < .01 (max 1) | Unplanted p < .05 (max 2) | 5% plant p < .01 (min 16) | Negative | Positive |
|---|---:|---:|---:|---|---|
| o and a | 0 | 0 | 4 | pass | fail |
| e runs | 0 | 2 | 2 | pass | fail |
| Line finals, v2 | 1 | 1 | 2 | pass | fail |

The sample matches the original log (32 herbal B pages, 377 lines).
T520 draws 12 pages per trial and uses 20,000 relabelings per test.
Its `median_p` is the eleventh ordered value. The original plan's quire Q
caveat for hand 3 stands. This replay uses the fixed sample and tests no
hand or quire contrast.

## Earlier records

[The archive comparison](archive.csv) separates the older control, its timing
and the preliminary spread log from the replay. Only the amended program was
available in the commit history. The original plan's amendment describes the
earlier version. V1 could change only final r to m. V2 can change any
non-m final to m. The old timing belongs to its own machine and run.

| V1 against replay | Entries | Equal | Different |
|---|---:|---:|---:|
| Shared JSON fields | 1224 | 1224 | 0 |
| JSON under changed final plant | 460 | 216 | 244 |
| Fields added in v2 | 828 | — | — |
| Shared log lines after removing new estimators | 18 | 18 | 0 |
| Log lines under changed final plant | 5 | 0 | 5 |

| Final control p < .01 | 0% | 1% | 2% | 5% | 10% | 20% |
|---|---:|---:|---:|---:|---:|---:|
| V1 archive | 1 | 1 | 1 | 1 | 1 | 1 |
| V2 archive and replay | 1 | 1 | 1 | 2 | 1 | 14 |

### Preliminary spread, descriptive only

The original spread generator was absent. [First reconstruction](spread.csv)
compares each archived line with a pooled, in-sample calculation without hand
groups. It uses sample SD across pages, full T520 position fields and the
unweighted mean page rate for binomial SD. Agreement allows 1e-14 for floating
point and rounds residual SDs to the archived four decimals. The fully adjusted
a SD is .0058, which rounds to F594's .006. T520's actual control leaves each
page out of its baseline. The preliminary SD alone cannot establish a detection floor.

The first reconstruction missed five rows. [Follow-up definitions](definitions.csv)
show every nonempty subset of T520's position fields and both rate weights.
Using the pooled rate in sqrt(p(1−p)/mean page opportunities) and taking position
as paragraph-start flag and word position fits all archived rows together.
These choices are compatible with the log. The log cannot identify the original
generator uniquely.

| SD | Archive | First | Follow-up |
|---|---:|---:|---:|
| Binomial o | .01489054 | .01498395 | .01489054 |
| Binomial a among o or a | .04961423 | .04953399 | .04961423 |
| Position only, o | .0218 | .0219 | .0218 |
| Position only, a | .0289 | .0306 | .0289 |
| Position only, e | .0494 | .0469 | .0494 |

## Commands and exits

Run from the worktree root with the cached environment in [plan.md](plan.md).
The timing step ran before the scope commit. The remainder ran afterward.

```sh
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
R=$HOME/Source/voynich-research
D=$HOME/Source/voynich-log/dl
O=results/t1160/replay
nice -n 10 mkdir -p "$O"
nice -n 10 uv run -q --offline --no-project --python 3.14 --with numpy==2.5.5 python -I -B -u scripts/t1160_pilot.py "$R" "$D/bible" "$O" "$D" "$O" > "$O/pilot.log"
nice -n 10 uv run -q --offline --no-project --python 3.14 --with numpy==2.5.5 python -I -B -u scripts/t520_line_hands.py "$R" "$D/bible" "$O" "$D" "$O" control > "$O/control_v2.log"
nice -n 10 uv run -q --offline --no-project --python 3.14 --with numpy==2.5.5 python -I -B -u scripts/t520_power.py "$R" "$D/bible" "$O" "$D" "$O" > "$O/power.log"
nice -n 10 python3 -I -B scripts/t1160_compare.py
nice -n 10 python3 -I -B scripts/t1160_compare.py --verify
nice -n 10 uv run -q --offline --no-project --python 3.14 --with numpy==2.5.5 python -I -B -u scripts/t1160_spread.py "$R" "$D/bible" "$O" "$D" "$O" > results/t1160/spread.csv
nice -n 10 uv run -q --offline --no-project --python 3.14 --with numpy==2.5.5 python -I -B -u scripts/t1160_spread.py "$R" "$D/bible" "$O" "$D" "$O" --definitions > results/t1160/definitions.csv
nice -n 10 git diff --exit-code 7917f46a -- scripts/t520_line_hands.py scripts/t520_power.py results/t520
```

| Command | Exit |
|---|---:|
| mkdir and pilot | 0 each |
| T520 control (failed gate, normal return) | 0 |
| T520 power | 0 |
| compare, including cmp for each original | 0 each |
| compare --verify | 0 |
| spread and spread --definitions | 0 each |
| git diff of original files | 0 |
| Mutation below | 1 as expected |

```sh
nice -n 10 python3 -I -B scripts/t1160_compare.py --mutate
```

The check rejects an in-memory change of the primary detection count from 4 to
5 at `oa.rows.3.oa.p01`. It leaves both sets of files intact.
