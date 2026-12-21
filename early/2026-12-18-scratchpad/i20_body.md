T377 asks whether paragraph ends use letter forms. T375 found that a line end turns `r` into `m`. A paragraph end is a stronger stop: does it use the same end forms as a line end, or its own (the `-in`/`-ey` closings)? Given the rest of the word, glyph excess at paragraph-final words against in-line use, z against shuffling positions within each word head, correlation with the line-end vector, then pairing and an undo check for each form. Script `scripts/t377_paragraph_end_forms.py` at a5d08a0; the rule is in `tasks.csv` (T377) and printed by the report.

**Earlier results that bear on this**
- T375 (F383): `m` is `r`'s line-end form (line-end excess +.152, z 36; undo m->r 56% -> 77%, other partners 10%).
- T374 (F382): word ends change before any pen jump.
- Local check: with 200 draws plain Latin shows no form (`m` z 1.9); a 3-draw crash run flagged one, which is why the run uses 500 draws.

**Checkout and files**
- Your worktree `~/Source/voynich-log-i16`: `git fetch -q origin && git switch -c runs/i20-t377 origin/main` (main is at a5d08a0 or later). Write only `results/t377/` (`t377_ZL3b-n.md`, `t377_IT2a-n.md`, `zl.log`, `it.log`, `done.txt`).
- Data: `~/Source/voynich-log/dl` (read-only). `~/Source/voynich-research` at 816e49d is read-only input.
- Never edit scripts, `tasks.csv`, `findings.csv`, `README.md` or `STRUCTURE.md`. Other runners use `~/Source/voynich-log` and the other worktrees: do not touch them.

**Budget:** 2 processes at `nice -n 10` (the two transcriptions at once).

**Commands** (macmini: `python3.14`)
```sh
cd ~/Source/voynich-research
W=~/Source/voynich-log-i16; D=~/Source/voynich-log/dl; R=$W/results/t377; mkdir -p $R
(nice -n 10 python3.14 -I -B $W/scripts/t377_paragraph_end_forms.py . $D/bible $W/scripts $D voynich_20261028/data/ZL3b-n.txt $R/t377_ZL3b-n.md > $R/zl.log 2>&1; echo "zl exit $?" >> $R/done.txt) &
(nice -n 10 python3.14 -I -B $W/scripts/t377_paragraph_end_forms.py . $D/bible $W/scripts $D voynich_20261028/data/IT2a-n.txt $R/t377_IT2a-n.md > $R/it.log 2>&1; echo "it exit $?" >> $R/done.txt) &
wait
```
Run it in one background shell. If your background watcher does not fire, check `done.txt` yourself.

**Stop conditions:** if a line in `done.txt` is not `exit 0`, stop and post the last 30 lines of that run's `.log`; do not edit the script or rerun on your own.

**Acceptance (each can fail)**
- `done.txt` holds `zl exit 0` and `it exit 0`.
- Each `.md` table has 5 rows (2 Latin controls, Voynich A+B, A, B).
- Each `.md` ends with a line containing `Verdict:`; if it reads `control-failed`, say so first in your report.

**Push:** commit `results/t377/` on `runs/i20-t377` as `Add T377 results`, push, post a closing comment with both reports pasted and the commit hash. Leave the issue open.

**Graph:** none needed.

**Estimate:** about 5–10 min (500 draws x 5 texts per transcription).

**Depends on:** #19.

**Follow-on:** report to the coordinator and wait for the next task.
