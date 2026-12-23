# T1563: recount of T291

**Verdict: supported.** All 61 checks in checks.csv pass. Every value equals the logged one at its
last printed digit, so no tolerance was needed. Both gate outcomes follow (RESET fails,
CONTINUOUS passes) and so does the call, control-failed.

The match holds under the reviewed code's conventions, read after the blind pass was pushed.

| Text | Logged | Blind pass | Reviewed conventions |
|---|---|---|---|
| Voynich A+B | -0.06 (-0.59 to +0.52) | -0.07 (-0.62 to +0.48) | -0.06 (-0.59 to +0.52) |
| Voynich A | -0.28 | -0.35 | -0.28 |
| Voynich B | +0.25 | +0.34 | +0.25 |
| RESET | +1.13 (-0.08 to +2.55) | -0.31 (-0.89 to +0.12) | +1.13 (-0.08 to +2.55) |
| CONTINUOUS | -1.70 (-4.74 to +0.81) | -0.26 (-0.85 to +0.20) | -1.70 (-4.74 to +0.81) |

The blind pass reaches the same call. Its control values differ because the report does not say how
the near-the-pen scribe copies.

The ZL loaders used (vx.py, the S79 reader) keep letters inside {...}. No older loader was needed.

## What ran
From the worktree root, one process at nice 10, Python 3.14. All exited 0.

    python3.14 -B scripts/t1563_recount.py <scratch>/blind1.json
    bash scripts/t1563_run.sh t1563_recount.py <scratch>/blind
    bash scripts/t1563_run.sh t1563_reviewed.py <scratch>/rev2
    python3.14 -B scripts/t1563_checks.py results/t1563/recount.json results/t1563/checks.csv
    python3.14 -B scripts/t1563_show.py results/t1563/recount.json
    python3.14 -B scripts/t1563_quires.py

The first attempts at the first command and at the reviewed run exited 1 on setup errors in the
recount scripts (arguments the shared loaders read at import; a missing loader setup call).

Reviewed run: hash seeds 0 to 4 and a repeat give identical files. Blind run: the repeat is
identical; hash seeds differ by at most 9e-16 (blind_spread.txt), from feature order.

## Unstated steps
See unstated.csv. The exploratory variants (panels merged, fRos in quire N) leave both gates and the
call unchanged.

## Exploratory, after seeing results
Single CONTINUOUS seeds (8 groups) range from -3.60 to +1.25. Seed 21 alone has an interval above 0
(+0.14 to +2.27) with no reset in the scribe.

## Text slips in T291's files
- results/t291.md:11 "10 quire starts": the ZL headers give 8 quire changes in the B layout.
  fRos (quire N) gets quire '?' at scripts/t291_quire_reset.py:102, because the header pattern at
  scripts/anomaly_map.py:16 skips it. RESET therefore also clears the previous page twice inside
  quire N.
- tasks.csv:292 says foldout panels are merged and pages taken in $P order. The controls do neither
  (scripts/t291_quire_reset.py:107-109), and results/t291.md does not say so.
- findings.csv:293 "7 of 17 quires": these are 17 quire by language groups from 12 quires.
- scripts/t291_quire_reset.py:14 says the scribe has two changes from S79; it also takes resets and
  a join rate J.

## Note on the history
Commit 5d91eb6f holds a local scratch path in results/t1563/blind_run.txt. The next commit removes
it. The pushed commit was not rewritten.
