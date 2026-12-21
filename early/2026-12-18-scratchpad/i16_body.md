T371 asks which way the vertical echo runs. A scribe glancing up while writing can copy only from the line above (the line below is not written yet), so only the lower word of an echo pair bends its first glyph toward the word above. A copyist working line for line from an exemplar also anticipates the exemplar's next line, so upper words bend too. Bend = how much less typical a word's first glyph is for the rest of the word, in echo pairs against chance matches. Script `scripts/t371_echo_direction.py` at 3830fe4; the rule is in `tasks.csv` (T371) and printed by the report.

**Earlier results that bear on this**
- T358 (F354): words repeat the first glyph of the word straight above (O/E 1.10, z 7.1, mostly B); Bible poured into the same lines and the T331 generator do not.
- T357 (F353): earlier line-to-line nulls let a word land under itself; this script uses T357's corrected null.
- Smoke run (20 draws, local): controls behave (perseveration lower z 25 / 11, two-way both >= 2.9). The plain-control check was made one-sided after it.

**Checkout and files**
- New worktree `~/Source/voynich-log-i16` on branch `runs/i16-t371` (already created from main at 3830fe4). Write only `results/t371/` (`t371_ZL3b-n.md`, `t371_IT2a-n.md`, `zl.log`, `it.log`, `done.txt`).
- Data: `~/Source/voynich-log/dl` (read-only). `~/Source/voynich-research` at 816e49d is read-only input.
- Never edit scripts, `tasks.csv`, `findings.csv`, `README.md` or `STRUCTURE.md`. Two other runners use `~/Source/voynich-log` and `~/Source/voynich-log-i18`: do not touch them.

**Budget:** 1 process at `nice -n 10`.

**Commands** (macmini: `python3.14`)
```sh
cd ~/Source/voynich-research
W=~/Source/voynich-log-i16; D=~/Source/voynich-log/dl; R=$W/results/t371; mkdir -p $R
caffeinate -is sh -c "nice -n 10 python3.14 -I -B $W/scripts/t371_echo_direction.py . $D/bible $W/scripts $D voynich_20261028/data/ZL3b-n.txt $R/t371_ZL3b-n.md > $R/zl.log 2>&1; echo \"zl exit \$?\" >> $R/done.txt; nice -n 10 python3.14 -I -B $W/scripts/t371_echo_direction.py . $D/bible $W/scripts $D voynich_20261028/data/IT2a-n.txt $R/t371_IT2a-n.md > $R/it.log 2>&1; echo \"it exit \$?\" >> $R/done.txt"
```
Run it in one background shell. If your background watcher does not fire, check `done.txt` yourself.

**Stop conditions:** if a line in `done.txt` is not `exit 0`, stop and post the last 30 lines of that run's `.log`; do not edit the script or rerun on your own.

**Acceptance (each can fail)**
- `done.txt` holds `zl exit 0` and `it exit 0`.
- Each `.md` has 9 rows in its first table (Voynich A+B, A, B, and 6 controls) and ends with a line containing `Verdict:`.
- The ZL perseveration rows show lower-word z >= 3; if not, say so (the verdict then reads control-failed).

**Push:** commit `results/t371/` on `runs/i16-t371` as `Add T371 results`, push, post a closing comment with both `.md` files pasted and the commit hash. Leave the issue open.

**Graph:** none needed.

**Estimate:** about 10 min per transcription (1,000 draws x 9 texts); about 20 min in all.

**Depends on:** T358 (logged in `findings.csv`, F354).

**Follow-on:** report to the coordinator and wait for the next task.
