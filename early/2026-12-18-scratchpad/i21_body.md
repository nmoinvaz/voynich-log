T378 is an allograph detector. A scribe's free variants of one letter make word pairs that differ in that glyph only and are used in the same places. For every glyph pair: word types (>= 5 tokens) differing only there, their context similarity (neighbours within the line, pages) as a residual against all one-glyph minimal pairs of similar frequency, and a z per glyph pair. Script `scripts/t378_allographs.py` at a5d08a0; the rule is in `tasks.csv` (T378) and printed by the report.

**Earlier results that bear on this**
- T376 (F384): `p` and `f` swap back to `t` and `k` equally (54% / 53%), a hint that `k`/`t` may be one letter.
- T375 (F383): `m`/`r` is a positional pair; this detector looks for free variants and is not expected to find positional ones.
- Local check (Latin rows only): planted u/V tops the Latin pairs at z 9.8; plain Latin's best natural pair reaches z 4.9, so the Voynich bar is that + 2.

**Checkout and files**
- Your worktree `~/Source/voynich-log-i18`: `git fetch -q origin && git switch -c runs/i21-t378 origin/main` (main is at a5d08a0 or later). Write only `results/t378/` (`t378_ZL3b-n.md`, `t378_IT2a-n.md`, `zl.log`, `it.log`, `done.txt`).
- Data: `~/Source/voynich-log/dl` (read-only). `~/Source/voynich-research` at 816e49d is read-only input.
- Never edit scripts, `tasks.csv`, `findings.csv`, `README.md` or `STRUCTURE.md`. Other runners use `~/Source/voynich-log` and the other worktrees: do not touch them.

**Budget:** 2 processes at `nice -n 10` (the two transcriptions at once).

**Commands** (macmini: `python3.14`)
```sh
cd ~/Source/voynich-research
W=~/Source/voynich-log-i18; D=~/Source/voynich-log/dl; R=$W/results/t378; mkdir -p $R
(nice -n 10 python3.14 -I -B $W/scripts/t378_allographs.py . $D/bible $W/scripts $D voynich_20261028/data/ZL3b-n.txt $R/t378_ZL3b-n.md > $R/zl.log 2>&1; echo "zl exit $?" >> $R/done.txt) &
(nice -n 10 python3.14 -I -B $W/scripts/t378_allographs.py . $D/bible $W/scripts $D voynich_20261028/data/IT2a-n.txt $R/t378_IT2a-n.md > $R/it.log 2>&1; echo "it exit $?" >> $R/done.txt) &
wait
```
Run it in one background shell. If your background watcher does not fire, check `done.txt` yourself.

**Stop conditions:** if a line in `done.txt` is not `exit 0`, stop and post the last 30 lines of that run's `.log`; do not edit the script or rerun on your own.

**Acceptance (each can fail)**
- `done.txt` holds `zl exit 0` and `it exit 0`.
- Each `.md` table has 5 rows (2 Latin controls, Voynich A+B, A, B).
- Each `.md` ends with a line containing `Verdict:`; if it reads `control-failed`, say so first in your report.

**Push:** commit `results/t378/` on `runs/i21-t378` as `Add T378 results`, push, post a closing comment with both reports pasted and the commit hash. Leave the issue open.

**Graph:** none needed.

**Estimate:** about 2 min.

**Depends on:** #19.

**Follow-on:** report to the coordinator and wait for the next task.
