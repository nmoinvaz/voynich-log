# T1815 plan (issue #1423)

Does the Gibbs decipherer's blind read (.908, F1889) hold on other ciphers from the same generator and plaintext source?
A build task: no manuscript text is decoded, no sealed benchmark target and no benchmark cipher is run.
Written and pushed before any value it judges. Steps the issue leaves open are chosen here and marked "chosen".
Values seen before this plan was written: solver timing (about 190 s per blind restart in T1801 round 2), the passage offsets,
and the freshness shares below. They decide nothing but the freshness bar.

## Materials

| Item | Source |
|---|---|
| Generator | T580 x .25, p_h .05, B layout: `results/t587/`, `scripts/t587_gen.py`; built as T1806 built fresh ciphers (`t1806_bench.generator`, `t1806_bench.make`, T814's plaintext swap) |
| Decipherer | `gibbs_t1801` at the main checkout, driven by `scripts/t1801_run.py` (`blind_problem`, `text`, `binary`, `scored`) at round 2's settings (`results/t1801/round2.md`, F1889), through the backend T1811's harness uses (F1891) |
| Cipher text and truth | the cipher's own unit records; the solver sees glyph words only |
| Letter model | the Latin Bible tail (words after 30,000) of `~/Source/voynich-log/dl/bible`, less the six passages below (chosen) |

The generator reads the manuscript's page headers (`ZL3b-n.txt` under the research checkout, as T580 does) only to lay out the
cipher's pages. T459's hard-coded macOS path to that file is replaced at run time by this task's script; no old script is edited.
No IVTFF text line is read. `dl/ivtff` does not exist on this machine and nothing here needs it.

## Ciphers

Six development ciphers, scribe seeds 901 to 906. Plaintext: a window of 56,000 letters of the whole Latin Bible (2,865,356 letters,
letters as `cipher_letters` cuts them), starting at the first word start at or after letter 200,000 + 430,000 k, k = 0 to 5.
The cipher is the first 23,000 written words of the generated text, lines kept (T1806's cut).

| Seed | Window start (letter) | First verse | Last verse reached | Share of the window's 40-letter windows found in the letter model's text |
|---:|---:|---|---|---:|
| 901 | 200,002 | Exodus 26:2 | Leviticus 6:29 | .0036 |
| 902 | 630,008 | Judges 11:5 | 1 Samuel 5:5 | .0001 |
| 903 | 1,060,001 | 1 Chronicles 16:8 | 2 Chronicles 9:4 | .0102 |
| 904 | 1,490,001 | Psalm 118:86 | Proverbs 18:3 | .0022 |
| 905 | 1,920,000 | Ezekiel 9:6 | Ezekiel 27:34 | .0072 |
| 906 | 2,350,000 | Luke 3:1 | Luke 17:24 | .0160 |

* The Latin Bible head (first 30,000 words, letters 0 to 159,003) holds T580 seed 900's and T535's plaintext (the first 38,152 letters)
  and T1801's development text. T1806's targets are Pliny or T535. All six windows lie past letter 200,000, so none touches any of them.
* The head is too short for six disjoint full windows, so they come from the tail, which is the letter model's training text.
  Chosen: the model's text is the tail with the six windows removed (2,370,353 letters, `train_t1815`), so no plaintext is in its model.
  Parallel passages (Chronicles with Kings, Luke with Matthew) leave verbatim runs in the model. Freshness bar (chosen, set after the
  shares above were seen): each window's share under .02. The shares are recomputed by the script and reported.
* The README names the windows by letter offset and verse, as the table does.

## Soundness gate (T1806's, run on each cipher)

Reader recovery at least `E.BAR` (.985), no shared spelling, no changed edge, no word over the cap, and the freshness bar.
A cipher that fails is reported and left out of the decision; seeds and windows are not changed.

## Solving

* Problem: `blind_problem` (blind splits, `Q_TWO` .5, alpha 1.0, `P_END` .5) on the cipher's glyph words.
* Schedule, round 2's: T0 5, 1,000 annealing sweeps, 200 sweeps at temperature 1, up to 50 argmax sweeps, 10 swap proposals per unit.
* Restarts: 24 per cipher, solver seeds 3 to 8 with 4 restarts each. Restart seeds are `restart_seed("t1815-<scribe seed>", seed, restart)`.
  The result is the restart with the highest joint of the 24 (first in seed, restart order on a tie).
* Letters recovered and split match are `scored` (T587's metric: a letter counts only where its word's split is the true one; j=i, v=u).
* CPU seconds of each binary run come from its own rusage (`wait4`). They go to `timing.jsonl` and are left out of the byte comparison.
* 4 worker threads at `nice -n 10`.

## Controls

Run first, in this order, each committed before the next step.

| # | Control | Pass bar |
|---:|---|---|
| 1 | Generation path: the plaintext swap with the stock text (letters 0 to 56,000) at seed 900 | `dump(lines)` byte-identical to `results/t580/B_seed900.lines.jsonl` and the unit records byte-identical to `results/t587/t580_B_units.jsonl` |
| 2 | Positive: the tune cipher (T580 B seed 900, `results/t587/t580_B_units.jsonl`) blind, with the standard letter model, solver seeds 3 to 8 and name `blind` (seeds 3 to 5 are round 2's own 12 restarts) | result's letters recovered >= .80. Reported: whether round 2's 12 joints reproduce (relative 1e-9) |
| 3 | Negative: the tune cipher with its words in shuffled order (`random.Random("1815-shuffle")`, truth moved with the words), standard letter model, solver seeds 3 to 5, name `blind-shuffled` | result's letters recovered < .30 |
| 4 | Independent joint: each scored result's reported joint against `t1801_score.joint` | relative difference <= 1e-6 and decoded letters equal |

Control 1 or 2 failing is control-failed: the scored part is not run. Control 3 failing is control-failed too (a decipherer that
reads shuffled text proves nothing); the scored part is not run. Control 4 is checked after scoring; a failure makes the run control-failed.
Control 2 is chosen as .80 because one restart in 12 read the tune cipher in round 2 (1 of 12), so a platform change in floating point
can move which restarts read; the bar is the read bar below, with 24 restarts.

## Decision

A cipher is **read** when its result's letters recovered are at least .80 (chosen; F1889 is .908 and the tune cipher's other 11
restarts read .03 to .13). Per cipher the README also reports the share of its 24 restarts that read at least .5, and whether
the highest-joint restart is one of them.

With n sound ciphers (n = 6 expected):

| Verdict | Rule |
|---|---|
| Supported | n >= 5 and read >= 5/6 of n (5 of 6, or 5 of 5) |
| Refuted | read <= 1/3 of n (2 of 6) |
| Mixed | anything between (3 or 4 of 6) |
| Undecided | n < 5, or a repeat check below fails |

* A cipher with no restart at .5 or more is a search miss, one with such a restart whose kept result is under .5 is a selection miss.
  Both count as not read and are named as such.
* Undecided also when the run was not byte-identical on a second run (outside timing), or the problem files differ across `PYTHONHASHSEED`.
* No bar changes after a value is seen. A part of the plan found wrong is reported in the README with both readings.

At the tune cipher's rate (1 restart in 12), 24 restarts miss it with chance (11/12)^24 = .12. If the true rate per cipher is as low as that,
the chance of 5 or more reads in 6 is about .84. A refuted verdict from search misses alone is therefore possible, and the README gives
the restart shares so that it can be read that way.

## Repeats and hash seeds

* The whole run (generation, controls, scoring) is run a second time into a scratch folder; every file of `results/t1815/` except
  `timing.jsonl`, `log/` and the README is compared byte for byte.
* The solver's problem file is hashed for every cipher under `PYTHONHASHSEED` 0 to 4 (`env PYTHONHASHSEED=K python3.14 -B -s`).
  The generator itself asserts `PYTHONHASHSEED=0`.

## Outputs

```
scripts/t1815_run.py     generation, controls, scoring, joint check
scripts/t1815_run.sh     the build and the ordered phases, with the logs
scripts/t1815_graph.py   letters recovered against joint, one panel per cipher
results/t1815/
  plan.md  README.md  t1815.svg
  gen.jsonl               each cipher: window, soundness, freshness, file hash
  control1.json  control2.jsonl  control2.json  control3.jsonl  control3.json
  scored.jsonl            one row per restart
  summary.json            per cipher and the verdict inputs
  hashseeds.json          problem-file hashes per PYTHONHASHSEED
  states/                 the kept state of each result
  timing.jsonl            CPU and wall seconds per restart
  log/                    stdout and stderr of each phase with exit codes
```

Cipher text and plaintext files stay in the scratch folder; `gen.jsonl` holds their sha256.

## Limits known in advance

* The six ciphers share the T580 tables and the Latin Bible's style; a read here says nothing about other tables or languages.
* They share the schedule's tune cipher's generator, so a pass means the schedule is not tuned to seed 900's draws, not that it reads the manuscript.
* Seeds 3 to 5 are round 2's solver seeds; the restart names differ, so the six ciphers' restarts are new draws.
