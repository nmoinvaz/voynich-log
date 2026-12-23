# T1477: recount of T412a and T412a2

## Verdict: refuted, on one count in F443's text

F443 (findings.csv) says the plants had "no false alarms in 24 unplanted letters". Both reports list
25 unplanted rows (Latin A 4, Latin B 9, German A 4, German B 8), and the recount finds the same 25.
The issue's hypothesis repeats the 24. The count has no draws, so it must match exactly.

Nothing else that decides fails: 414 of 415 deciding checks pass. T412a is control-failed (Latin A
plant: d wins 0.56 against 0.57, bar 0.95). T412a2's plants pass, with no false alarm, and both
layouts read mixed. o wins 0 and qo at most 0.015 (printed 0 to 2%) in the y cells. Line-initial y
is not shown to stand in for o or qo. That result holds.

The 25 rows were visible in the reports before plan.md was committed. The plan made F443's numbers
deciding all the same, and the verdict follows it.

## Checks (checks.csv)

| Set | Rows | Fail |
|---|---:|---:|
| Deciding | 415 | 1 |
| Not deciding (gap mean and interval ends) | 222 | 5 |

The five other failures are gap columns, which no rule or logged claim uses. Their tolerances did
not cover the plant's own draw, and they stay as set.

| Report line | Column | Printed | Recount |
|---|---|---:|---:|
| results/t412a/t412a.md:15 | low end | +1.000 | +1.036 |
| results/t412a/t412a.md:29 | gap mean | -1.323 | -1.183 |
| results/t412a2/t412a2.md:14 | gap mean | -1.655 | -1.733 |
| results/t412a2/t412a2.md:15 | low end | +1.000 | +1.036 |
| results/t412a2/t412a2.md:29 | gap mean | -1.323 | -1.183 |

## What ran

Python 3.14, standard library, one process at nice -n 10. All exit codes were 0, except a first
run of t1477_checks.py, which stopped on an empty-list error and was fixed.

    python3.14 -I -B scripts/t1477_recount.py ~/Source/voynich-log/dl results/t1477/blind.json
    python3.14 -I -B scripts/t1477_recount.py ~/Source/voynich-log/dl results/t1477/blind_dropbraces.json --drop-braces
    python3.14 -I -B scripts/t1477_code.py ~/Source/voynich-log/dl results/t1477/code.json
    env PYTHONHASHSEED=K python3.14 -B -s scripts/t1477_code.py ~/Source/voynich-log/dl <scratch>/codeK.json
    python3.14 -I -B scripts/t1477_checks.py .

- blind.json was run twice and was byte-identical. It was pushed before any reviewed code was read,
  apart from the two docstrings.
- code.json follows the reviewed code's conventions with own seeds. Seeds 0 to 4 gave the same
  bytes: nothing depends on set order. Both runs use 400 reps, as the reviewed code does.
- The loader is unchanged since T412a was logged, so no second loader is judged.
  blind_dropbraces.json is a side run with letters in {...} deleted.
- Exploratory: the two reviewed scripts, run with PYTHONHASHSEED=0, reproduce both reports byte for
  byte.

## Unstated steps

See unstated.csv. The reports give neither the pour source and order, the word cleaning, the score's
smoothing, nor the seed. The one that matters is the pour. Under the blind pour T412a still fails its
control, but in Latin B instead of Latin A.

## Text slips

- findings.csv, F443: "24 unplanted letters" should be 25.
- findings.csv, F443: "the Latin plant ran out of source words" is Latin A. Latin B's rate was also
  capped at 1.00 (results/t412a/t412a.md:14) and passed.
- scripts/t412a2_line_start_y.py, docstring: names only the Latin A cap.
