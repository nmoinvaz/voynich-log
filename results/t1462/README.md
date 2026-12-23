# T1462: recount of T418e and T422a

## Verdict: supported

T418e's and T422a's values, control outcomes and calls follow from the stated rules once the
unstated steps take the reviewed code's conventions, its seeded draws included.

The verdict rests on a seeded replay: a separate implementation that reuses the reviewed seeds and
random call order. All 127 deciding rows match it. With independent random streams, 14 deciding rows
fail the plan's tolerances. All 14 depend on a random draw. The plan did not foresee this, and the
replay was not in the plan. A reader who requires independent streams should read those 14 as
failures.

| Run | Rows | Deciding | Failing | Deciding failing |
|---|---:|---:|---:|---:|
| Seeded replay (replay_checks.csv) | 365 | 127 | 1 | 0 |
| Independent streams (checks.csv) | 365 | 127 | 22 | 14 |

## Failing rows

| Where | Rows | Cause |
|---|---|---|
| t418e.md:15, 18, 21, 24 | other: pairs, last O/E, z (12 deciding), length O/E, z (6 not deciding) | The reference line is one random draw. The plan counted the pairs as exact and gave O/E and z permutation error only. |
| t418e.md:9, 12 | Latin plant pairs, 3163 vs 3157 and 10427 vs 10422 (2 deciding) | The planted words are random, so the pair count is too. The plan set it exact, stricter than the issue's rule for a control's count over its plants. With the spread SD of 2.9 and 4.5, both would pass that rule. |
| findings.csv:454 | F453 B IT2a "elsewhere 1.00-1.01": 1.024 (not deciding) | Same draw. |
| t422a.md:43 | B peak SD "about .014": .0150, replay .0145 (not deciding) | ZL peak over z. IT2a gives .014. |

The tolerances are unchanged. Every control outcome and layout call matches in both runs. Every
T422a table value passes in both.

The T422a control tolerances are wide with 10 runs: a count of 0 of 10 passes up to 4 of 10.

## The other rows across draws (exploratory)

40 reference draws, 200 permutations each (other_draws.csv).

| Text | Layout | O/E mean | SD | Min | Max | T418e |
|---|---|---:|---:|---:|---:|---:|
| ZL | A | 0.980 | 0.029 | 0.902 | 1.042 | 1.030 |
| ZL | B | 1.002 | 0.012 | 0.975 | 1.026 | 1.014 |
| IT2a | A | 0.982 | 0.022 | 0.936 | 1.024 | 0.979 |
| IT2a | B | 1.000 | 0.012 | 0.963 | 1.022 | 0.997 |

The reference averages 1.00 in B. No B draw reaches the above values of 1.055 and 1.045.

## Blind pass

blind.json and blind_checks.csv, committed before the code was read. The reports leave most of the
parse unstated, and the blind choices missed most pair counts (230 of 326 rows fail). Blind
O/E above: B 1.053 and 1.046 in ZL and IT2a (logged 1.055 and 1.045), A 1.014 and 1.019 (logged
1.052 and 1.060). The differences are listed in unstated.csv. No single step was isolated as the cause.

Before the code, only the two module docstrings were read from the scripts, because neither report
states its rule fully.

The first independent comparison also added the reference draw's spread to the other rows'
tolerances. The plan does not set that, so it was removed and the runs repeated.

## Loader

The reviewed reader keeps the letters inside {...} and has not changed since these results were
logged. No logged-era variant applies.

## Unstated steps

See unstated.csv. Two matter beyond pair counts:

- T418e applies one control flag to both layouts. Read per layout, B passes its controls and would
  be undecided, not control-failed (IT2a O/E 1.045 is under 1.05).
- The other-line reference is one seeded random draw.

## Text slips

| File and line | Slip |
|---|---|
| findings.csv:454 (F453) | "can't be scored in A" implies B could be. t418e.md:28 reports B as control-failed too. |
| findings.csv:454 (F453) | "elsewhere 1.00-1.01" holds for the drawn lines only. Draws range from 0.96 to 1.03 in B. |
| results/t418e/t418e.md:3 | The two reference pair sets are not defined, and the random draw is not mentioned. |
| results/t422a/t422a.md:3 | Every offset needs the word at d=0 to be a middle word. The 400 Voynich permutations are not stated. |
| results/t422a/t422a.md:16 | "shuffled p0 and m set q": m is not defined. |

## Commands

One process at nice 10, python3.14 -I -B. Exit codes are in run.log. The two independent runs and the
two replays are byte-identical.

```
t1462_recount.py <dl> results/t1462/blind.json
t1462_recount.py <dl> results/t1462/blind_keep.json braces=keep
t1462_compare.py (first version) . results/t1462/blind.json results/t1462/blind_checks.csv
t1462_reviewed.py <dl> results/t1462/recount.json
t1462_reviewed.py <dl> results/t1462/replay.json replay
t1462_compare.py . results/t1462/recount.json results/t1462/checks.csv
t1462_compare.py . results/t1462/replay.json results/t1462/replay_checks.csv
t1462_other.py <dl> results/t1462/other_draws.csv
```
