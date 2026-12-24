# T1576 plan: recount of T822 (F913)

Written before any count. Issue 1179.

## What had been read

`results/t822/`, the T822 task row, F913, the findings and task rows of the five producers,
and the producers themselves (`scripts/t294_catchwords.py`, `t365_paragraph_formulas.py`,
`t679_pairs.py`, `t782_plant.py`, `t782_run.sh`, `t789_pairs.py`) with `results/t294.md` and
`results/t365.md`. One `grep` pulled the V1 digest line from `results/t813/V1/inputs.csv`.
No `scripts/t822_*` or `scripts/t813_*` file has been opened.

## Question

Do F913's numbers and calls follow when the V1 input is built again and the five producers are
rerun unedited through a new wrapper?

## Parse steps

1. **V0.** `ZL3b-n.txt` from `~/Source/voynich-log/dl/ivtff/`, sha256 `bf5b6d4a…`.
   IT2a `7f27a8b0…`, GC2a `b09570cb…`. All three must match T822's manifest.
2. **V1.** `scripts/t1576_v1.py`. Lines starting with `#` are copied unchanged. On every other
   line each `[x:y]` or `[x:y:z…]` group is replaced by `y`, the second branch. Nothing else
   changes. The group count must be 817 and the sha256 must be
   `3258d9176bf04dc1b1d8b3f7d25df39bba3f128e95336c0830ac0e03ba71e3e8`.
3. **Trees.** `scripts/t1576_wrap.py` builds one tree per variant outside the repository:
   byte copies of `scripts/`; a copy of each `results/` folder a producer writes or that is
   edited (`t658`, `t679`, `t782`, `t789`); links to the other `results/` folders; an overlay
   of the research repo and of the dl folder in which only `ZL3b-n.txt` is a real file (V0
   bytes or V1). Outputs that a producer must write are removed from the copies first, so a
   stale archived file cannot pass as a new one.
4. **Isolation.** An audit hook logs every file a producer opens. A V1 step fails if it opens a
   file with V0's ZL3b bytes.
5. **T658 column.** T679 stops on V1 unless the ZL3b column of `results/t658/tables.md` holds
   V1's edge counts (T822's report states this). The counts are computed with T658's own loader
   on V1 and written into the V1 tree's copy only. The seven pairs stay as T658 chose them.

## What runs

| Step | Producer | Variants |
|---|---|---|
| T294 | `t294_catchwords.py REPO` | V0, V1 |
| T365 | `t365_paragraph_formulas.py REPO BIBLES WORK DL` | V0, V1 |
| T679 | `t679_pairs.py REPO BIBLES SCRIPTS DL` | V0, V1 |
| T782 | `t782_plant.py … fixture, gate x2, score x2, fa x2, report` | V0, V1 |
| T789 | `t789_pairs.py REPO BIBLES SCRIPTS DL`, after T782 of the same variant | V0, V1 |
| 1,000 draws | T679 with `range(1, 21)` changed to `range(1, 1001)` in a tree copy; T782 and T789 with `TRIALS` set to 1000 at run time and T789's archive check off | V0, V1 |

V0 runs first. Each V0 output is compared byte for byte with the archived file and each V1
output with `results/t822/V1/` and the manifest.

The wrapper and my other scripts use the standard library only and run under
`python3.14 -I -B`. T679 imports numpy, so producers run under `uv run --with numpy`.
Producers get a clean environment with `-P -s -B`, not `-I`, because `-I` ignores
`PYTHONHASHSEED`. One process at a time (at most two), `nice -n 10`, one thread.

**Repeat and hash seeds.** The whole V0 and V1 recount runs twice, with `PYTHONHASHSEED` 0 and
1, and the outputs are compared with `cmp`. T294 and T365 also run with seeds 2, 3 and 4. A
producer whose output differs between seeds is run over all of seeds 0 to 4 and judged by the
spread. The 1,000-draw companions run once, with seed 0, unless they take under 5 minutes.

## Tolerances

`half` is half the last printed digit of T822's value.

| Kind | Values | Tolerance |
|---|---|---|
| Exact | group count, digests, match and word counts, quire and page counts, shares that are a count over a count (F763 raw share), the ten F373 verdicts, edge counts, T658 column, bars, calls | equal to the last printed digit |
| Random-page ratio | F296 next page over random (4,457 draws) | 4·√(SE₁²+SE₂²)+half; SE = r·√((1−q)/(n·q)), q = random hits/n |
| Excess over a drawn null mean | F874, F880 excess (10,000 draws) | 4·√(SE₁²+SE₂²)+half; SE = null sd/√10000 |
| p or share from draws | F763 p (10,000), F874 and F880 p (10,000), false-alarm rates | 4·√(SE₁²+SE₂²)+half; SE = √(p(1−p)/n). At 0, 1 or the floor in either run, SE from the pooled p̄ = (hits₁+hits₂+1)/(n₁+n₂+2) |
| Count of draws | gate hits out of 20, 400 or 1,000 | the same rule on hits/n; the gate's pass or fail must also follow |

The producers run unedited with their own seeds, so exact equality is expected. Each row also
records whether it matched exactly.

## Rules applied per finding

Taken from the table in T822's report.

| Finding | Holds if | Untestable if |
|---|---|---|
| F296 | quire-end exact and one-edit matches stay 0, and next-page exact and one-edit rates stay above the random-page rates | no gate |
| F373 | the ten per-edge verdicts equal V0's | no gate |
| F763 | T679's Verdict column equals V0's for ZL3b, IT2a and GC2a | clean over 1/20 or plant under 18/20 |
| F874 | T782's overall call, ZL gate and IT2a gate equal V0's | ZL gate fails |
| F880 | the excess falls from set a to b to c in both readings, and no ZL set b or c score reaches its bar with a passing gate | per set, a gate fails |

## Which rows decide

**Deciding:** the V1 digest and group count; F296's 0 of 17 (both), the four ratios; F373's ten
verdicts; F763's call, raw share and p; F874's ZL excess, p, bar, call and both gates; F880's
three excesses, three p values and gates; the T658 column; each finding's call.

**Not deciding** (reported, and a mismatch is a text slip or a note): the 1,000-draw companions
and IT2a's false-alarm rate, the byte-identity and file counts, and the report's prose claims
(what moved, the 400-set false-alarm count, the o→q pool size).

## Verdict rule

supported if every deciding row matches and the gate outcomes and calls follow. refuted if one
deciding row fails, with the case. undecided if a deciding check cannot run.
