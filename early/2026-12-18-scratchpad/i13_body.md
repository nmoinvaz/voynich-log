T363: religious cribs at the book's and sections' openings and ends

A 15th-century scribe opened a book or a section with an invocation and closed with Deo gratias or Explicit. Each crib's letters are forced into the T362 square-table key at the place a scribe would write it; the rest of the key is solved. A true crib should score higher at its place than at 30 decoy paragraph starts (z). Controls plant the invocation at the start of coded Latin, Italian and German Bible text and test the true crib against a scrambled one. Script `scripts/t363_cribs.py` at 836b08d; the rule is in `tasks.csv` (T363) and printed by the report.

**Earlier results that bear on this**
- #12 (T362): the square table and the two-side order-4 solver this test uses.
- Local smoke test, Latin control, crib at token 0: 48 s per solve (2 restarts x 4M), decode reads Genesis ("innominedominiamen" then "…noe ex vino didicisset quae…").
- Key-free page-head screen (local): one word heads only 3–4% of pages, so a fixed-code page-head invocation is already refuted; the script reprints it.

**Checkout and files**
- `~/Source/voynich-log`, on a new branch `runs/i13-t363` from main. Write only `results/t363/` (`control.jsonl`, `voynich.jsonl`, `t363.md`, `control.log`, `voynich.log`, `done.txt`).
- `~/Source/voynich-research` at 816e49d is read-only input.
- Never edit scripts, `tasks.csv`, `findings.csv`, `README.md` or `STRUCTURE.md`.

**Budget:** 12 worker processes at `nice -n 10`.

**Commands** (macmini: `python3.14`)
```sh
cd ~/Source/voynich-log && git switch main && git pull -q && git switch -c runs/i13-t363 && (cd solver && cargo build --release)
cd ~/Source/voynich-research
L=~/Source/voynich-log; R=$L/results/t363; mkdir -p $R; export VOYNICH_ANNEAL=$L/solver/target/release/anneal
caffeinate -is sh -c "nice -n 10 python3.14 -I -B $L/scripts/t363_cribs.py . $L/dl/bible $L/scripts $L/dl $R 12 control 4000000 2 > $R/control.log 2>&1; echo \"control exit \$?\" >> $R/done.txt; nice -n 10 python3.14 -I -B $L/scripts/t363_cribs.py . $L/dl/bible $L/scripts $L/dl $R 12 voynich 4000000 2 > $R/voynich.log 2>&1; echo \"voynich exit \$?\" >> $R/done.txt"
```
Run it in one background shell. On a crash, rerun the same command: finished solves are skipped. If the controls fail, the voynich phase runs nothing and exits 0; that is expected. If your background watcher does not fire, check `done.txt` yourself.

**Stop conditions:** if a line in `done.txt` is not `exit 0`, stop and post the last 30 lines of that phase's `.log`; do not edit the script.

**Acceptance (each can fail)**
- `done.txt` holds `control exit 0` and `voynich exit 0`.
- `control.jsonl` has 558 lines.
- `voynich.jsonl` has 552 lines if the controls pass, else it is absent.
- `t363.md` ends with a line containing `Verdict:`.

**Push:** commit `results/t363/` on `runs/i13-t363` as `Add T363 results`, push, post a closing comment with `t363.md` pasted and the commit hash. Leave the issue open.

**Graph:** none needed.

**Estimate:** 558 control solves x 48 s / 12 workers: about 40 min; Voynich 552 solves: about 40 min.

**Depends on:** #12.

**Follow-on:** report to the coordinator and wait for the next task.
