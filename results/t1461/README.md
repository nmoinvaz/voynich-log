# T1461: recount of T413b (F438)

## Verdict: refuted, on the control outcome only

Every number in the report and in F438 is within tolerance. The control-failed status does not follow from
the recount's seed 1, the run the plan named in advance.

Failing case: Latin poured into ZL, layout A, braces kept. z of the last pairs is 2.31 and the matched 5th
percentile is 1.94, so the Latin control passes (logged: 1.97 against 2.15, fail). All four controls then
pass, and ZL and IT2a read "as mid-line" in A and B. The rule gives "refuted (the pen leads into the last
word as elsewhere)" for both layouts, not "control-failed".

| Check | Result |
|---|---|
| Deciding rows | 62 of 67 pass |
| Other rows | 34 of 34 pass |

The five failing rows are one event: Latin A call, control Latin A, controls overall, layout A verdict,
layout B verdict.

The outcome depends on the seed. Latin A sits on its threshold:

| Latin A over seeds 1-20, braces kept | mean | sd |
|---|---:|---:|
| z of the last pairs | 2.00 | 0.16 |
| matched 5th percentile | 2.07 | 0.18 |

The control fails as logged in 15 of 20 seeds and passes in 5 (seed 1 among them). So the logged
"control-failed" is the more frequent outcome but not a stable one. The junction result itself does not move:
the Voynich ratios are 1.04 to 1.26 at seed 1, and the swap control passes in all 20 seeds.

## Loader

The code as committed and as logged keeps the letters inside {...}. The report's counts need them kept, so
that is the judging reading. With them deleted (column recount_braces_deleted, not judged) the controls still
fail at seed 1, through Latin B instead of Latin A; over 20 seeds they fail in 17.

## Blind pass

The blind pass (blind_seed1.json, own parse) did not reproduce the pair counts: ZL A 1228 against 1225, ZL B
1982 against 1975, IT2a A 1218 against 1217, and ZL B paragraph-last 463 against 460. The reviewed code drops
whole words holding a character outside a-z and leaves out the rosettes page. See unstated.csv and
counts.json.

## Exploratory, after seeing results

Replaying the code's random streams (Random(413) for all cells in order, Random(4131) for the swap) in a
script that does not import it reproduces all 88 table values to the last digit (replay.json).

## What ran

Python 3.14.7, standard library only, one process at nice 10. Run from the repository root. IVTFF files and
Latin.xml come from ~/Source/voynich-log/dl; the two IVTFF files are byte-identical to the archive's copies.

`run SCRIPT ARGS` stands for
`python3.14 -I -B -c 'import runpy,sys; sys.path.insert(0,"scripts"); sys.argv=sys.argv[1:]; runpy.run_path(sys.argv[0],run_name="__main__")' SCRIPT ARGS`.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1461_recount.py ~/Source/voynich-log/dl <scratch>/s1.json 1` (blind) | 0 |
| `run scripts/t1461_reviewed.py ~/Source/voynich-log/dl counts.json counts` | 0 |
| `run scripts/t1461_reviewed.py ~/Source/voynich-log/dl replay.json replay` | 0 |
| `run scripts/t1461_reviewed.py ~/Source/voynich-log/dl seeds.json seeds 20` (twice) | 0, 0 |
| `python3.14 -I -B scripts/t1461_checks.py results/t413b/t413b.md seeds.json checks.csv > checks.txt` (on each) | 0, 0 |

The two seed runs, checks.csv and checks.txt are byte-identical between runs.

## Unstated steps

Listed with effects in unstated.csv. The two that change exact counts are the dropping of words with other
characters and the left-out rosettes page.

## Text slips

None found in results/t413b/t413b.md or the F438 row of findings.csv.
