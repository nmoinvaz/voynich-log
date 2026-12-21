T379 tests lead-in strokes. After a pen jump (a line start), words start with `y`, `s`, `d`, `t` more often than mid-line (T375), but swapping that glyph for another does not make ordinary words. A scribe may instead add a lead-in stroke where the pen lands, so deleting the first glyph would. Per glyph: the share of line-initial words whose rest (glyph deleted) is a word used mid-line, against the same share for mid-line words with that glyph; z by shuffling labels. Script `scripts/t379_lead_in.py` at d2d87d3; the rule is in `tasks.csv` (T379) and printed by the report.

**Earlier results that bear on this**
- T375 (F383): start side (exploratory): `y`, `s`, `d` excess at line starts and after stems, no clear pairing.
- T377 (F385): paragraph ends use the line-end `m`.
- Local crash check: a planted new letter Q failed the control (no mid-line baseline), so the control plants `e`; with it the control passes (planted e: 76% vs 9%, z 53).

**Checkout and files**
- Your checkout `~/Source/voynich-log`: `git fetch -q origin && git switch -c runs/i22-t379 origin/main` (main is at d2d87d3 or later). Write only `results/t379/` (`t379_ZL3b-n.md`, `t379_IT2a-n.md`, `zl.log`, `it.log`, `done.txt`).
- Data: `~/Source/voynich-log/dl` (read-only). `~/Source/voynich-research` at 816e49d is read-only input.
- Never edit scripts, `tasks.csv`, `findings.csv`, `README.md` or `STRUCTURE.md`. Other runners use the other checkouts on this machine: do not touch them.

**Budget:** 2 processes at `nice -n 10` (the two transcriptions at once).

**Commands** (macmini: `python3.14`)
```sh
cd ~/Source/voynich-research
W=~/Source/voynich-log; D=~/Source/voynich-log/dl; R=$W/results/t379; mkdir -p $R
(nice -n 10 python3.14 -I -B $W/scripts/t379_lead_in.py . $D/bible $W/scripts $D voynich_20261028/data/ZL3b-n.txt $R/t379_ZL3b-n.md > $R/zl.log 2>&1; echo "zl exit $?" >> $R/done.txt) &
(nice -n 10 python3.14 -I -B $W/scripts/t379_lead_in.py . $D/bible $W/scripts $D voynich_20261028/data/IT2a-n.txt $R/t379_IT2a-n.md > $R/it.log 2>&1; echo "it exit $?" >> $R/done.txt) &
wait
```
Run it in one background shell. If your background watcher does not fire, check `done.txt` yourself.

**Stop conditions:** if a line in `done.txt` is not `exit 0`, stop and post the last 30 lines of that run's `.log`; do not edit the script or rerun on your own.

**Acceptance (each can fail)**
- `done.txt` holds `zl exit 0` and `it exit 0`.
- Each `.md` table has rows for 6 texts (2 Latin controls, Voynich A+B, A, B on the start side; A+B on the end side).
- Each `.md` ends with a line containing `Verdict:`; if it reads `control-failed`, say so first in your report.

**Push:** commit `results/t379/` on `runs/i22-t379` as `Add T379 results`, push, post a closing comment with both reports pasted and the commit hash. Leave the issue open.

**Graph:** none needed.

**Estimate:** a few minutes.

**Depends on:** #20.

**Follow-on:** report to the coordinator and wait for the next task.
