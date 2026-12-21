T399 asks whether the Voynich reads as a language once each word is turned around: if the scribe wrote each plaintext word backwards and then enciphered it with one glyph group per letter, reversing each word's groups lets T351's solver read it. All earlier solver runs read words left to right. The run is T351 unchanged (chunks from 100/200 pair merges per layout, Rust solver, 8 restarts x 4M moves) with each word's chunks reversed in both the real and the shuffled order. T351's controls are reused, since the forward cipher being undone is the same. Script `scripts/t351_chunk_solve.py` at a90c0ad (phases `voynich-rev` and `voynich-mirror`); rules in `tasks.csv` (T399, T400).

T400 runs right after with the other order of steps: enciphered first, then each word written backwards glyph by glyph (phase `voynich-mirror`). The two orders differ only where one letter is several glyphs: T399 keeps each group intact (`dy·ee·k·qo`), T400 reverses inside it too (`ydeekoq`), and chunks are learned on the mirrored words.

**Earlier results that bear on this**
- #9 (T351): forward reading. Controls 30 of 32 solvable at 95–100%. Best non-Arabic share .20 (B 200 Croatian); bar .5. 27 min with 14 workers here, controls included.
- #10 (T360): T351's Arabic flag (1.11) is not a decode (independent starts agree on 31%). Arabic is left out of the decision.
- #24, #25 (T381): cleaning positional forms leaves the best share at .16–.21.
- T398 (F421, exploratory): by vowel placement no language read backwards fits the Voynich; this run is the direct test.

**Checkout and files**
- Your worktree `~/Source/voynich-log-i16`: `git fetch -q origin && git switch -c runs/i37-t399 origin/main` (main at a90c0ad or later). Write only `results/t399/` and `results/t400/` (each: `control.jsonl` copied from `results/t351/`, `voynich.jsonl`, `voynich.log`, `done.txt`, `t351.md`).
- Data: `~/Source/voynich-log/dl` (read-only). `~/Source/voynich-research` at 816e49d is read-only input.
- Never edit scripts, `tasks.csv`, `findings.csv`, `README.md` or `STRUCTURE.md`.

**Budget:** 14 worker processes at `nice -n 10`.

**Commands** (macmini: `python3.14`)
```sh
W=~/Source/voynich-log-i16; D=~/Source/voynich-log/dl; R=$W/results/t399; M=$W/results/t400; mkdir -p $R $M
cp $W/results/t351/control.jsonl $R/control.jsonl; cp $W/results/t351/control.jsonl $M/control.jsonl
(cd $W/solver && cargo build --release)
export VOYNICH_ANNEAL=$W/solver/target/release/anneal
cd ~/Source/voynich-research
caffeinate -is sh -c "nice -n 10 python3.14 -I -B $W/scripts/t351_chunk_solve.py . $D/bible $W/scripts $D $R 14 voynich-rev > $R/voynich.log 2>&1; echo \"voynich exit \$?\" >> $R/done.txt; nice -n 10 python3.14 -I -B $W/scripts/t351_chunk_solve.py . $D/bible $W/scripts $D $M 14 voynich-mirror > $M/voynich.log 2>&1; echo \"voynich exit \$?\" >> $M/done.txt"
```
Run the long line in one background shell. If your background watcher does not fire, check `done.txt` yourself.

**Stop conditions:** if either `done.txt` does not read `voynich exit 0`, stop and post the last 30 lines of that `voynich.log`; do not edit the script or rerun on your own.

**Acceptance (each can fail)**
- Both `done.txt` files hold `voynich exit 0`.
- Each `voynich.jsonl` has 60 lines (2 layouts x 30 solvable controls), with `"kind": "voynich-rev"` in t399 and `"kind": "voynich-mirror"` in t400.
- `results/t399/t351.md` and `results/t400/t351.md` exist. Its verdict line uses T351's rule, which counts Arabic; the coordinator applies T399's rule (Arabic left out). If any non-Arabic share is >= .5, say so first in your report.

**Push:** commit `results/t399/` and `results/t400/` on `runs/i37-t399` as `Add T399 and T400 results`, push, post a closing comment with both `t351.md` reports pasted and the commit hash. Leave the issue open.

**Graph:** none needed.

**Estimate:** 30–50 min (2 x 60 Voynich jobs, 14 workers).

**Depends on:** #9, #33 (runs after it on this machine).

**Follow-on:** report to the coordinator and wait for the next task.
