# T971: replay of T543

**supported.** T543's committed scripts, rerun unchanged on the current data, reproduce every number in
`results/t543/t543.md` and in finding F614. All 1,153 values in `t543.json` are equal.

Full replay, no subset: 20 texts (seeds 650-654) and both controls, on origin/main at ff4589cb with the research
checkout at 816e49d8. Plan: plan.md. 506 s for the three commands.

## Commands

From the worktree root. `R=~/Source/voynich-research`, `DL=~/Source/voynich-log/dl`,
`OUT=$PWD/results/t971/replay/t543`, `WORK` a scratch folder. `results/t971/replay/t533` is an uncommitted symlink to
`../../t533`.

| Command | Exit |
|---|---:|
| `PYTHONHASHSEED=0 OMP_NUM_THREADS=1 gtimeout 2700 nice -n 10 uv run -q --no-project python -P -s -B scripts/t971_run.py scripts/t543_own_model.py $R $DL/bible $WORK $DL $OUT $DL > $OUT/t543.log 2>&1` | 0 |
| `nice -n 10 uv run -q --no-project python -P -s -B scripts/t543_report.py $R $DL/bible $WORK $DL $OUT > $OUT/report_stdout.txt` | 0 |
| `nice -n 10 uv run -q --no-project python -P -s -B scripts/t543_graph.py $PWD/results/t971/replay > $OUT/graph_stdout.txt` | 0 |
| `nice -n 10 uv run -q --no-project python -I -B scripts/t971_compare.py > results/t971/table.md` | 0 |

No patched copies and no extra packages. `scripts/t971_run.py` runs the old script with its two-worker pools held to
one worker (one-process limit on this machine). So the log lines and the keys of `t543.json` come in another order.

## Compared

| File | Result |
|---|---|
| t543.json values | 1,153 logged, 1,153 replayed, 0 differ |
| controls.md | byte-identical |
| italian_A_seed650.layout.json | byte-identical |
| italian_A_seed650.lines.jsonl | byte-identical |
| italian_B_seed650.layout.json | byte-identical |
| italian_B_seed650.lines.jsonl | byte-identical |
| pliny20_A_seed650.layout.json | byte-identical |
| pliny20_A_seed650.lines.jsonl | byte-identical |
| pliny20_B_seed650.layout.json | byte-identical |
| pliny20_B_seed650.lines.jsonl | byte-identical |
| t543.json | bytes differ, key order only (jobs finished in another order) |
| t543.md | byte-identical |
| t543.svg | byte-identical |
| t543.log | 94 and 94 lines; same lines when sorted: True |

| F614 and t543.md number | Logged | Replayed | Match |
|---|---|---|---|
| Verdict | favored | favored | yes |
| italian B misses per seed; median | 3,1,1,1,2; 1 | 3,1,1,1,2; 1 | yes |
| italian A misses per seed; median | 5,2,3,1,5; 3 | 5,2,3,1,5; 3 | yes |
| pliny20 B misses per seed; median | 2,1,2,2,2; 2 | 2,1,2,2,2; 2 | yes |
| pliny20 A misses per seed; median | 3,5,3,2,5; 3 | 3,5,3,2,5; 3 | yes |
| Reader, lowest and highest of 20 | 99.34%, 99.92% | 99.34%, 99.92% | yes |
| Split share B, medians It / Pl; Voynich | 28.2% / 24.3%; 41.2% | 28.2% / 24.3%; 41.2% | yes |
| Near-repeat B, medians It / Pl; Voynich | +31.5% / +30.9%; +29.4% | +31.5% / +30.9%; +29.4% | yes |
| Seeds missing near-repeats B, It / Pl | 1 / 1 | 1 / 1 | yes |
| Seeds missing word types B, It / Pl | 2 / 5 | 2 / 5 | yes |
| Split share A, medians It / Pl; Voynich | 11.4% / 9.8%; 33.2% | 11.4% / 9.8%; 33.2% | yes |
| Near-repeat A, medians It / Pl; Voynich | +64.0% / +50.8%; +24.9% | +64.0% / +50.8%; +24.9% | yes |
| Seeds missing near-repeats A, It / Pl | 5 / 5 | 5 / 5 | yes |
| Seeds missing word types A, It / Pl | 4 / 5 | 4 / 5 | yes |
| Seeds missing word-pair MI B, It / Pl | 5 / 3 | 5 / 3 | yes |
| Seeds missing word types, T533 Latin B / A | 4 / 5 | 4 / 5 | yes |
| T533 Latin A near-repeat median | +45.7% | +45.7% | yes |
| A slot-regular type share, medians It / Pl; Voynich | 58.3 / 59.1; 50.4 | 58.3 / 59.1; 50.4 | yes |
| h2 chars B, medians It / Pl; Voynich | 2.283 / 2.260; 1.996 | 2.283 / 2.260; 1.996 | yes |
| h2 chars A, medians It / Pl; Voynich | 2.338 / 2.323; 2.143 | 2.338 / 2.323; 2.143 | yes |
| Reader model words, Italian / Pliny held out | 40,007 / 343,835 | 40,007 / 343,835 | yes |
| Latin seed 600 lines and layout, B and A | {'B': [True, True], 'A': [True, True]} | {'B': [True, True], 'A': [True, True]} | yes |
| T518 controls pass | True | True | yes |
| Texts failing the reader or table checks | [] | [] | yes |

## Disagreements with the text

One sentence, not a reproduction failure. `results/t543/t543.md:130` (from `scripts/t543_report.py:52`) says "A varies
from 1 to 5 misses across seeds on both new plaintexts". Italian A is 1 to 5. Pliny A is 2 to 5 (its lowest is seed
653, 2 misses). The old values and the replayed ones agree; the sentence is wrong for Pliny. No median or verdict
depends on it.

F614's ranges (split share B 24-28%, A 10-11%; A near-repeats +51-64%) are the Italian and Pliny medians. T533's
Latin medians are outside two of them (A split 9.3%, A near-repeats +45.7%), though the row says the gaps recur "on all
three plaintexts". The gaps do recur.

## Not covered

- T533's Latin seeds 601-604 were read from `results/t533/t533.json`, not rerun. Seed 600 is byte-identical.
- F614's "rescored here" check on the saved seed-650 texts was not repeated separately. The replayed texts are
  byte-identical and score the same in the run.
- The Latin Bible medians (B 1, A 2) come from T533's file.
