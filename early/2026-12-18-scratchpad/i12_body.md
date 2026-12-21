T362: square table, each word a row part plus a column part coding two letters

A scribe coding letter pairs would draw a square: row letters down the side, column letters across the top, each cell word = row part + column part. Words are split blindly into two parts (EM); the 40 most common parts per side are the table's symbols. Controls code each language's held-out Bible text with the B layout's own parts, re-split blindly, and are solved; solvable languages are then solved on Voynich A and B. Script `scripts/t362_square.py` at 3c50099; the rule is in `tasks.csv` (T362) and printed by the report.

**Earlier results that bear on this**
- T362 premise (local, F370): a table code of running text is excluded (Voynich R .18–.19 vs .68–.92); word-aligned pairing gives .25–.41, so the solve still runs.
- #8 (T353) and #11 (T361): pair and mixed-length designs are unreadable on controls (6–17%); this design has two small alphabets instead.
- Solver change at 3c50099: letter shares are held per side (row, column). The old solver found consonant-row, vowel-column gibberish that outscored the true key. Local smoke test, Latin control, order 4, 1 restart x 4M moves: 86% of letters (ceiling 89%).

**Checkout and files**
- `~/Source/voynich-log`, on a new branch `runs/i12-t362` from main. Write only `results/t362/` (`control.jsonl`, `voynich.jsonl`, `t362.md`, `control.log`, `voynich.log`, `done.txt`). Leave `results/t362/premise.md` as it is.
- `~/Source/voynich-research` at 816e49d is read-only input.
- Never edit scripts, `tasks.csv`, `findings.csv`, `README.md` or `STRUCTURE.md`.

**Budget:** 12 worker processes at `nice -n 10` (another project uses some cores).

**Commands** (macmini: `python3.14`)
```sh
cd ~/Source/voynich-log && git switch main && git pull -q && git switch -c runs/i12-t362 && (cd solver && cargo build --release)
cd ~/Source/voynich-research
L=~/Source/voynich-log; R=$L/results/t362; mkdir -p $R; export VOYNICH_ANNEAL=$L/solver/target/release/anneal
caffeinate -is sh -c "nice -n 10 python3.14 -I -B $L/scripts/t362_square.py . $L/dl/bible $L/scripts $L/dl $R 12 control 4000000 8 > $R/control.log 2>&1; echo \"control exit \$?\" >> $R/done.txt; nice -n 10 python3.14 -I -B $L/scripts/t362_square.py . $L/dl/bible $L/scripts $L/dl $R 12 voynich 4000000 8 > $R/voynich.log 2>&1; echo \"voynich exit \$?\" >> $R/done.txt"
```
Run it in one background shell. On a crash, rerun the same command: finished jobs are skipped. If no control reaches 60%, the voynich phase runs nothing and exits 0; that is expected. If your background watcher does not fire, check `done.txt` yourself.

**Stop conditions:** if a line in `done.txt` is not `exit 0`, stop and post the last 30 lines of that phase's `.log`; do not edit the script.

**Acceptance (each can fail)**
- `done.txt` holds `control exit 0` and `voynich exit 0`.
- `control.jsonl` has 16 lines, each with `acc`.
- `voynich.jsonl` has 2 lines per control with `acc` >= 0.60.
- `t362.md` ends with a line containing `Verdict:`.

**Push:** commit `results/t362/` on `runs/i12-t362` as `Add T362 results`, push, post a closing comment with `t362.md` pasted and the commit hash. Leave the issue open.

**Graph:** none needed.

**Estimate:** about 7 min per job; controls about 15 min, Voynich up to 32 jobs about 25 min.

**Depends on:** #11.

**Follow-on:** report to the coordinator and wait for the next task.
