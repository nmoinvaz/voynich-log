T381 is a decode attempt on text cleaned of the scribe's positional forms, variant `clean`. It reruns T351's design (each common glyph group is one letter, solved with controls in 16 languages) with T351's seeds and settings on cleaned ZL text.
- `clean`: line-final `m` written back as `r`.
- `kt`: clean, plus `t` merged into `k` (`cth` into `ckh`), and paragraph first lines' `p`/`f` into `k` (`cph`/`cfh` into `ckh`).
If those forms were the noise that kept the solver from reading the text, the Voynich's share of its control's gain rises toward a decode. Script `scripts/t381_clean_decode.py` at f2ac782; the rule is in `tasks.csv` (T381) and printed by the report. The other variant runs on #25.

**Earlier results that bear on this**
- #9 (T351): plain text. Controls 28 of 32 solvable at 95–100%. Voynich best non-Arabic share .20 (B 200 Croatian), against a bar of .5. Took 27 min with 14 workers on this machine.
- #10 (T360): T351's Arabic flag (share 1.11) is not a decode: independent starts agree on 31% of letters. Arabic is left out of the decision.
- T375/T377 (F383, F388): line-final `m` stands mostly for `r`. T378 (F387): `k`/`t` is the top free-variant candidate, undecided.
- Local smoke run (20k moves, 1 restart): cleaning reaches the workers (chunk types differ from T351's).

**Checkout and files**
- Your worktree `~/Source/voynich-log-i18`: `git fetch -q origin && git switch -c runs/i24-t381-clean origin/main` (main is at f2ac782 or later). Write only `results/t381/clean/` (`control.jsonl`, `voynich.jsonl`, `control.log`, `voynich.log`, `done.txt`) and `results/t381/t381.md`.
- Data: `~/Source/voynich-log/dl` (read-only). `~/Source/voynich-research` at 816e49d is read-only input.
- Never edit scripts, `tasks.csv`, `findings.csv`, `README.md` or `STRUCTURE.md`. Other runners use the other checkouts on this machine: do not touch them.

**Budget:** 7 worker processes at `nice -n 10` (another runner uses 7 more for the other variant).

**Commands** (macmini: `python3.14`)
```sh
W=~/Source/voynich-log-i18; D=~/Source/voynich-log/dl; R=$W/results/t381; mkdir -p $R/clean
(cd $W/solver && cargo build --release)
export VOYNICH_ANNEAL=$W/solver/target/release/anneal
cd ~/Source/voynich-research
caffeinate -is sh -c "nice -n 10 python3.14 -I -B $W/scripts/t381_clean_decode.py . $D/bible $W/scripts $D $R 7 control clean > $R/clean/control.log 2>&1; echo \"control exit \$?\" >> $R/clean/done.txt; nice -n 10 python3.14 -I -B $W/scripts/t381_clean_decode.py . $D/bible $W/scripts $D $R 7 voynich clean > $R/clean/voynich.log 2>&1; echo \"voynich exit \$?\" >> $R/clean/done.txt"
nice -n 10 python3.14 -I -B $W/scripts/t381_clean_decode.py . $D/bible $W/scripts $D $R 1 report clean
```
Run the long line in one background shell. If your background watcher does not fire, check `done.txt` yourself.

**Stop conditions:** if a line in `done.txt` is not `exit 0`, stop and post the last 30 lines of that log; do not edit the script or rerun on your own.

**Acceptance (each can fail)**
- `done.txt` holds `control exit 0` and `voynich exit 0`.
- `control.jsonl` has 32 lines; `voynich.jsonl` has 2 lines per control with acc >= .60.
- `results/t381/t381.md` ends with a `Verdict:` line. Its `plain` row should read A best and B best as in T351 (B .20 Croatian), which checks the baseline. If it reads `control-failed` or `candidate decode`, say so first in your report.

**Push:** commit `results/t381/` on `runs/i24-t381-clean` as `Add T381 clean results`, push, post a closing comment with the report pasted and the commit hash. Leave the issue open.

**Graph:** none needed.

**Estimate:** 50–70 min (32 control jobs, then about 56 Voynich jobs, 7 workers).

**Depends on:** #9, #21.

**Follow-on:** report to the coordinator and wait for the next task.
