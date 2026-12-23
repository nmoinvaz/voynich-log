# T1204 plan: replay of T648

Issue #807. Written before any replay run.

## What can be replayed

T648 has two committed scripts, both standard library only.

| Script | Output | Original copy |
|---|---|---|
| `scripts/t648_control.py` (seed 257648) | pool sizes, altered copy, key | `results/t648/control/altered.md`, `key.csv`; README "707 places" |
| `scripts/t648_numbers.py` | printed list only | none saved; README says it alone points at four of the nine caught errors (L39, L89, L222, L257) |

Hand-made, not replayable: every class and weight in `audit.csv`, the wording in `corrections.csv`,
`corrections_used.csv`, `control/flags.csv` and the call that 9 of 10 flags count with no false flags.
So F730's 236 / 141 / 95 / 68 / 10 / 9 / 8 / 13 / 111 and "9 caught" come from judgment, not from a script.

## Inputs

Arm A, current data: origin/main d3e2c01b, both scripts as they stand. STRUCTURE.md has since had
T648's corrections applied, so the control script may stop on a missing old text.

Arm B, audit data: a snapshot of STRUCTURE.md, findings.csv, tasks.csv and `results/**/*.md` at
c655afe2, plus `corrections_used.csv` from HEAD (blob b005e27e, identical to `corrections.csv` at
c655afe2). The scripts are the HEAD copies, unchanged. REPO is already an argument, so no patch is needed.

## Commands

`S=/private/tmp/claude-501/t1204`, `O=results/t1204/replay`, `py` is
`nice -n 10 uv run -q --no-project python -I -B`.

```sh
# A
py scripts/t648_control.py . $O/current/altered.md $O/current/key.csv
py scripts/t648_numbers.py STRUCTURE.md .
# B
git archive c655afe2 -- STRUCTURE.md findings.csv tasks.csv ':(glob)results/**/*.md' | tar -x -C $S/snap
mkdir -p $S/snap/results/t648/control
cp results/t648/control/corrections_used.csv $S/snap/results/t648/control/
py scripts/t648_control.py $S/snap $O/audit/altered.md $O/audit/key.csv
py scripts/t648_numbers.py $S/snap/STRUCTURE.md $S/snap
py scripts/t648_numbers.py $O/audit/altered.md $S/snap
```

## Run time

A one-line stub through `t648_numbers.py` took 0.12 s. The whole replay is expected under 2 minutes,
so no subset. No multiprocessing, no solver, no drift scores.

## Also checked, by a new script, not a replay

`scripts/t1204_recount.py` tallies the committed `audit.csv` and counts the old texts of `corrections.csv`
in STRUCTURE.md at c655afe2 (occurs once, no overlap). It also matches flag lines to key lines.
It tests arithmetic only, not any judgment.

## Verdict

By the issue's rule, on the replayed scope: supported if `altered.md` and `key.csv` are byte-identical
and the 707 and four-of-nine claims reproduce. Arm B decides; arm A is reported.
