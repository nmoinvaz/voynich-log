# T1185 plan: replay T787

Issue #788, branch runs/i788-t1185 from origin/main (354a8930). Runner macmini. Written before any run of T787's scripts except the timing step below.

## Commands

From the repo root:

```
bash scripts/t1185_run.sh
```

It runs these, with `D=~/Source/voynich-log/dl/ivtff`, `O=results/t1185/replay`, each under `nice -n 10`, one process at a time:

```
python3.14 -I -B scripts/t787_sheet.py $D $O selftest > $O/logs/selftest.log
python3.14 -I -B scripts/t787_sheet.py $D $O gate     > $O/logs/gate.log
python3.14 -I -B scripts/t787_sheet.py $D $O score    > $O/logs/score.log
python3.14 -I -B scripts/t787_report.py $O            > $O/logs/report.log
```

* Seed 787, 20 bases, plant 0.25 and gate 16 are fixed in `t787_sheet.py`.
* `plan.md` and `plan.sha256` are copied from `results/t787/` into `$O`, since `score` checks them. They are inputs, not reproduced outputs.
* No old script is changed. No patched copy or path fix is needed.
* Python 3.14.10. No numpy. No solver call. Solver commit 73d38a1c (built, unused).
* ZL3b-n.txt sha256: bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc. T787 recorded no hash.

## Run time

One gate cell (pooled, base 1) takes 0.006 s (`scripts/t1185_time.py`, which prints only the time). The whole replay is seconds. No subset.

## Compared

* `counts.json`, the six gate files, `score.json`, `REPORT.md`, `gate.log`, `score.log`: byte for byte.
* `t787.svg`: byte for byte except the machine line, which names the host.
* Every number in F879's claim and effect columns, against the replay's `score.json`.
* T787 does not import `t156_161.py`, so no drift value is involved.

## Beside, not decisive

`scripts/t1185_beside.py` checks the numbers T787's `plan.md` says were seen before the rule was fixed: 34 sheets before the innermost drop, page sizes 6, 13 and 53, and B at base 1 failing at a 15% plant and reaching 17 of 20 at 20%. It imports the old script and sets `W`. No committed T787 command produced these.

## Not replayable

F879's evidence and limits also cite six selftest mutants and a counts-only neighbor-sheet follow-up. Neither has a committed script.

## Verdict

As the issue states: supported if every decisive number reproduces; refuted if one differs; undecided if a script cannot run.
