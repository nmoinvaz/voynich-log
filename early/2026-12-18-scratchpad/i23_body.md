T380 asks whether the line-break reset is an artifact of positional forms. Structure item 4 says the junction (last glyph -> next first glyph) stops at line breaks and plant stems. But ends before a pen jump are rewritten (`r` -> `m`) and starts after one take other glyphs, and either would hide a junction the text carries across the break. The test keeps only pairs where neither side is a positional form and compares the junction z across breaks with in-line pairs on the same pages, matched in size (T328 method). Script `scripts/t380_reset_without_forms.py` at d2d87d3; the rule is in `tasks.csv` (T380) and printed by the report.

**Earlier results that bear on this**
- T328: the junction holds across in-line spaces and stops at line breaks and drawing gaps.
- T375 (F383), T377 (F385): `m` is `r`'s form at line and paragraph ends.
- T374 (F382): word ends change before any pen jump; in A, gap ends look like line ends.
- Local crash check (Latin rows only): plain Latin junction across breaks z 5.5; planted M at rate .8 left too few unmarked pairs (666), so the rate is .4.

**Checkout and files**
- Your checkout `~/Source/voynich-log-i16`: `git fetch -q origin && git switch -c runs/i23-t380 origin/main` (main is at d2d87d3 or later). Write only `results/t380/` (`t380_ZL3b-n.md`, `t380_IT2a-n.md`, `zl.log`, `it.log`, `done.txt`).
- Data: `~/Source/voynich-log/dl` (read-only). `~/Source/voynich-research` at 816e49d is read-only input.
- Never edit scripts, `tasks.csv`, `findings.csv`, `README.md` or `STRUCTURE.md`. Other runners use the other checkouts on this machine: do not touch them.

**Budget:** 2 processes at `nice -n 10` (the two transcriptions at once).

**Commands** (macmini: `python3.14`)
```sh
cd ~/Source/voynich-research
W=~/Source/voynich-log-i16; D=~/Source/voynich-log/dl; R=$W/results/t380; mkdir -p $R
(nice -n 10 python3.14 -I -B $W/scripts/t380_reset_without_forms.py . $D/bible $W/scripts $D voynich_20261028/data/ZL3b-n.txt $R/t380_ZL3b-n.md > $R/zl.log 2>&1; echo "zl exit $?" >> $R/done.txt) &
(nice -n 10 python3.14 -I -B $W/scripts/t380_reset_without_forms.py . $D/bible $W/scripts $D voynich_20261028/data/IT2a-n.txt $R/t380_IT2a-n.md > $R/it.log 2>&1; echo "it exit $?" >> $R/done.txt) &
wait
```
Run it in one background shell. If your background watcher does not fire, check `done.txt` yourself.

**Stop conditions:** if a line in `done.txt` is not `exit 0`, stop and post the last 30 lines of that run's `.log`; do not edit the script or rerun on your own.

**Acceptance (each can fail)**
- `done.txt` holds `zl exit 0` and `it exit 0`.
- Each `.md` table has 2 Latin rows (line break, all and unmarked) and Voynich A+B, A, B rows for line break and plant stem.
- Each `.md` ends with a line containing `Verdict:`; if it reads `control-failed`, say so first in your report.

**Push:** commit `results/t380/` on `runs/i23-t380` as `Add T380 results`, push, post a closing comment with both reports pasted and the commit hash. Leave the issue open.

**Graph:** none needed.

**Estimate:** 30–90 min (100 matched samples x 200 permutations per row).

**Depends on:** #20.

**Follow-on:** report to the coordinator and wait for the next task.
