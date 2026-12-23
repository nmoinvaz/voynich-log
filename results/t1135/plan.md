# T1135: replay of T387, plan

Written before any replay output exists.

## Command

`scripts/t1135_run.sh`, run from the worktree root. It runs one process:

```
nice -n 10 python3.14 -I -B scripts/t387_runon_rhyme.py ~/Source/voynich-research \
    ~/Source/voynich-log/dl/bible - dl/t1135 results/t1135/replay/t387.md
```

Its stdout plus an `exit N` line goes to `results/t1135/replay/run.log`, the form of T387's `run.log`.
The seed (387) and the 200 shuffles are fixed in the script. The script is T387's, unchanged.
No patched copy is needed. No solver is called, so none is built. numpy is not imported.

## Inputs

| Input | Source |
|---|---|
| ZL3b-n, IT2a-n, vers.tsv (Macer) | `~/Source/voynich-research` at 816e49d |
| Latin.xml | `~/Source/voynich-log/dl/bible` |
| Pliny XML | `~/Source/voynich-log/dl/pliny` (linked into `dl/t1135/`) |
| Regimen pages | `dl/t1135/regimen/` (gitignored), fetched again 2026-12-22 |

`dl/regimen` is no longer in the main `dl`. The 104 pages were fetched again from the IntraText
address in `results/t387/SOURCE.md`. They and `pages.txt` are byte-identical to another session's
copy from earlier on 2026-12-22. Hashes of the Regimen and Pliny files are in `inputs.sha256`.
T387 kept no input hashes, so the replay output is the only check against T387's own inputs.

The imported modules and T387's script have no commits since b0af3c30 (T387's script commit).

## Time

`scripts/t1135_time.py` timed one `test()` on Voynich ZL, L=2, printing no measure: 5.2 s at load
average 13. The run has 12 such calls, 8 of them on 34k words, so about 1 minute.
This is under 1 hour, so there is no subset: the whole of T387 is replayed.

## Comparison

- `cmp` of `t387.md` and `run.log` against `results/t387/`.
- Every number in `t387.md`, cell by cell.
- Every number in F394, checked against the replayed table.

Decisive: the 12 rows' z and bump lag, the usable L list and the verdict line.
Not decisive: numbers F394 takes from other tasks (T109's 0.96-1.14x). No T387 script computes them.

## Verdict rule

As the issue states: supported if every decisive number reproduces exactly; refuted if one differs;
undecided if the script cannot run.
