# T1054 plan: replay of T478

Written before any replay run. Only timing output had been produced, in a scratch folder.

## Rule

The issue's rule (#657), unchanged. Supported if every decisive number reproduces exactly or the files are
byte-identical. Refuted if a decisive number differs. Undecided if a script cannot run.

## Scope

Full replay: all arms (p 0, .25, .5, 1), both sections, seeds 980-984. No subset.

## Commands

Run from `~/Source/voynich-research` (816e49d), in worktree `R=~/Source/voynich-log-wt/replay/t1054` (origin/main 206ba6f8).
Data: `~/Source/voynich-log/dl`.

    bash $R/scripts/t1054_run_all.sh

which runs, in order, recording each exit code in `exits.txt`:

    bash $R/scripts/t1054_run_gen.sh                  # 8 jobs, 2 at a time: {A,B} x {controls 0, write .25, .5, 1}
    bash $R/scripts/t1054_run_score.sh voy
    bash $R/scripts/t1054_run_score.sh rows TAG       # p000 p025 p050 p100, 2 at a time
    bash $R/scripts/t1054_run_score.sh L
    bash $R/scripts/t1054_run_score.sh report

Outputs go to `results/t1054/replay/`. `results/t478/` is not written.

## Changed copies

| File | Copy of | Change |
|---|---|---|
| `scripts/t1054_run_gen.sh` | `t478_run_gen.sh` | paths to this worktree and `dl`, output folder, `python3.14`, 2 processes instead of 4 |
| `scripts/t1054_run_score.sh` | `t478_run_score.sh` | paths, output folder, uv Python 3.14, calls `t1054_score.py` |
| `scripts/t1054_score.py` | `t478_score.py` | one line: `OUT = RES / "t1054/replay"`, since the old path is hard-coded |
| `scripts/t1054_run_all.sh` | new | chains the stages |

`t478_look.py`, `t478_boot.py` and every imported script run unchanged. `-I` is not used: the scripts need
`PYTHONHASHSEED=0` and assert that the environment is not ignored. They run with `-P -s -B` as written.

## Time

| Step | Measured | Count | Total |
|---|---:|---:|---:|
| generation job (A controls 0, 5 seeds) | 10.7 s | 8 | 1.4 min |
| one seed of rows | 28.5 s | 20 | 9.5 min |
| one L text | 0.9 s | 46 | 0.7 min |

About 12 min for one process, under the 1 h limit. Load average at timing was about 11.

## What is compared

- Generated texts: SHA-256 against all 80 lines of `results/t478/text_hashes.txt`.
- Every other file in `results/t478/` except `plan.md`: byte comparison, and number by number where bytes differ.
- Findings row F794: each number against the replayed output.
- Decisive: verdict, controls, unfitted rows met per arm, fitted cells kept/slipped/lost, seeds met per cell,
  lowest reader recovery, L calibration z values, texts.
- Not decisive: the host footnote in `t478.svg`.
