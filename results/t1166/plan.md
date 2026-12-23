# T1166 plan: replay T655

Issue #769. Written before any replay run.

## Scope

The full replay. No subset: T655 recorded 2-9 s per script, and one load step (parsing ZL3b-n with the old loader) took 0.18 s of wall time on the loaded Mac. The expected total is under 2 minutes, one process at `nice -n 10`.

No solver is used (solver commit in this tree: 73d38a1c). No script imports `t156_161.py`, so drift values do not arise. All scripts are standard library only.

## Commands

`W` is this worktree, `S` a scratch folder under `/private/tmp/claude-501/`, `O` is `W/results/t1166/replay`, `R` the research archive at 816e49d8, `D` is `~/Source/voynich-log/dl`. `S/L` holds two links, `dl` to `D` and `scripts` to `W/scripts`. `S/ledger` holds `tasks.csv`, `findings.csv` and `STRUCTURE.md` from 7b24ac2, the revision T655's README says it read.

From `R`:

    python -I -B W/scripts/t655_rerun.py W/early/2026-12-18-scratchpad/yn_facts.py O/rerun/yn_facts.txt S/L
    python -I -B W/scripts/t655_rerun.py W/early/2026-12-18-scratchpad/cores.py O/rerun/cores.txt . D/bible W/scripts D
    python -I -B W/scripts/t655_rerun.py W/early/2026-12-18-scratchpad/margin_premise.py O/rerun/margin_premise.txt . D/bible W/scripts D

From `W`:

    python -I -B scripts/t655_build.py S/ledger O
    python -I -B scripts/t483_apply.py O/corrections.csv S/ledger > O/dry_run.txt
    python -I -B scripts/t483_apply.py O/corrections_beyond.csv S/ledger > O/dry_run_beyond.txt

No argument line was recorded for the three reruns. These arguments follow from each script's `sys.argv` reads. `scripts/t1166_replay.sh` holds the commands. No old script is changed or copied.

## Decisive

- The values in F746, F747 and F748 (verdict text and `key_numbers`).
- Byte identity of the ten outputs with `results/t655/`: the three rerun files, five CSV files and two dry-run files.
- The counts in T655's README: 47 empty control cells at 7b24ac2, 53 and 2 cells, 6 tasks, 11 findings, 5 replacements.

## Not decisive

- `t655_build.py` run on today's ledger. It should stop, because the corrections have since been applied.
- The reading judgments in T655 (what each control cell should say, the verdicts to look at again). A rerun cannot test them.
- F749-F756 quote stored output of older scripts that T655 did not run. Byte identity of `new_findings.csv` only shows that the rows are reproduced.

## Rule

Supported if every decisive number reproduces or the files are byte-identical. Refuted if a decisive number differs. Undecided if a script cannot run.
