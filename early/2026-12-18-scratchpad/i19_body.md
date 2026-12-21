T374 asks whether the junction is made from both ends. The structure says the previous word's last glyph sets the next word's first glyph. A scribe could also make that by writing each word's end for the stroke that follows, so the space sits inside a joined pair. Then an end with no partner, before any pen jump, takes another form: at a line end and also before a plant stem inside the line. A habit of marking line ends would change line ends only. A forward-only scribe, who adapts only the start, changes neither. Tests: conditional MI of the last glyph and its position given the rest of the word, z against shuffling positions within each word head. Power: line-final words subsampled to the pre-gap count (686 in ZL). Script `scripts/t374_end_knows.py` at fdf42cf; the rule is in `tasks.csv` (T374) and printed by the report.

**Earlier results that bear on this**
- T219/T225 (F217, F223): about one glyph at each end of a word adapts to its neighbors.
- T328 (F337): the junction stops across a plant stem inside a line, as at a line break.
- #16 (T371, F381): the vertical echo reuses whole words; it does not bend spellings.
- Local control check (100 draws): plain Latin end side z 0.3 / 0.0; default ends injected before line ends and gaps 80.9 / 40.2; line ends only 66.4 / 0.0. Controls pass.

**Checkout and files**
- Your worktree `~/Source/voynich-log-i16`: `git fetch -q origin && git switch -c runs/i19-t374 origin/main` (main is at fdf42cf or later). Write only `results/t374/` (`t374_ZL3b-n.md`, `t374_IT2a-n.md`, `zl.log`, `it.log`, `done.txt`).
- Data: `~/Source/voynich-log/dl` (read-only). `~/Source/voynich-research` at 816e49d is read-only input.
- Never edit scripts, `tasks.csv`, `findings.csv`, `README.md` or `STRUCTURE.md`. Another runner uses `~/Source/voynich-log` (issue #17): do not touch it.

**Budget:** 2 processes at `nice -n 10` (the two transcriptions at once).

**Commands** (macmini: `python3.14`)
```sh
cd ~/Source/voynich-research
W=~/Source/voynich-log-i16; D=~/Source/voynich-log/dl; R=$W/results/t374; mkdir -p $R
(nice -n 10 python3.14 -I -B $W/scripts/t374_end_knows.py . $D/bible $W/scripts $D voynich_20261028/data/ZL3b-n.txt $R/t374_ZL3b-n.md > $R/zl.log 2>&1; echo "zl exit $?" >> $R/done.txt) &
(nice -n 10 python3.14 -I -B $W/scripts/t374_end_knows.py . $D/bible $W/scripts $D voynich_20261028/data/IT2a-n.txt $R/t374_IT2a-n.md > $R/it.log 2>&1; echo "it exit $?" >> $R/done.txt) &
wait
```
Run it in one background shell. If your background watcher does not fire, check `done.txt` yourself.

**Stop conditions:** if a line in `done.txt` is not `exit 0`, stop and post the last 30 lines of that run's `.log`; do not edit the script or rerun on your own.

**Acceptance (each can fail)**
- `done.txt` holds `zl exit 0` and `it exit 0`.
- Each `.md` table has 12 rows (6 texts x end and start sides) and a line containing `Verdict:`.
- The Voynich A+B end row has a numeric matched median and 5th percentile; the other rows show `nan` there.

**Push:** commit `results/t374/` on `runs/i19-t374` as `Add T374 results`, push, post a closing comment with both tables and verdicts pasted and the commit hash. Leave the issue open.

**Graph:** none needed.

**Estimate:** about 10 min.

**Depends on:** #16.

**Follow-on:** report to the coordinator and wait for the next task.
