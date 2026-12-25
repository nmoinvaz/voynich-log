# T1809 · Decode harness from solver to benchmark guesses and page readings

[Issue 1417](https://github.com/nmoinvaz/voynich-log/issues/1417) · [Plan](plan.md) · [Controls](control.jsonl) ·
[First control run](control_first.jsonl) · [Check 1](check1.jsonl) · [Check 2](check2.jsonl) · [Check 3](check3.jsonl) ·
[Check 4](check4.jsonl) · [Unreadable words](unreadable.jsonl)

**Built. All four checks passed.** A build task: no verdict on the manuscript. No sealed target was solved, `sealed/`
was not opened, and no manuscript text was solved or shown.

The positive control failed on its first run because its hand-written answer was wrong. See below.

## Checks

| Check | Value | Bar | Result |
|---|---|---|---|
| Positive control: toy consensus, toy guess | words and 10 counts equal; 1.0 and 1.0 | equal; 1.0 | passed, second run |
| Negative control: cut at every readable space; letters rotated | words differ; acc 0.0 | differ; < 1.0 | passed |
| 1. T580, true splits pinned: scorer's `acc` against the solver run's own | .990232 and .990232, difference 0.0, split 1.0 | <= 1e-9, split 1.0 | passed |
| 1, negative: letters rotated | differs by .955 | > .01 | passed |
| 2. True plaintext as the guess: t535 and pliny, clean and noisy | `acc` and `split` 1.0 on 4 of 4 | 1.0 | passed |
| 2, negative: letters shifted | .031, .031, .027, .027 | < .2 | passed |
| 3. Herbal B words and spaces against `counts.csv` | table below | all exact | passed |
| 4. Reruns with seed 0, hash seeds 0 to 4 for case (a) | 7 of 7 reruns byte-identical | all identical | passed |
| 4, negative: seed 1 | different bytes | different | passed |

The t535 and pliny truth files used by check 2 have the SHA-256 recorded for the sealed ones.

## Check 3, herbal Currier B (section code `H`)

| Count | Harness | T1802 |
|---|---:|---:|
| Consensus words read | 3,469 | 3,469 |
| Space after: all | 2,859 | 2,859 |
| Space after: some | 27 | 27 |
| Space after: doubtful | 205 | 205 |
| Space after: line end | 378 | 378 |
| Words in the built stream (all + line end) | 3,237 | 3,237 |

The stream's glyphs equal the consensus's in order. Reported only: 378 loci, 5,480 slots, 192 unit types, 721 slots
of units seen under 5 times, 12 unreadable words.

## Using it

From the worktree root. `SC` is `<scratch>`, `D` is `~/Source/voynich-log/dl`, `REPO` is `~/Source/voynich-research`.
Build the solver once with `scripts/t1809_run.sh build SC`; the binary is `SC/target/release/anneal_obj`.

Benchmark target (a name from `D/t1806_bench/cipher/`), then its score:

```
nice -n 10 python3.14 -B -s scripts/t1809_decode.py bench TARGET --repo REPO --bibles D/bible --dl D --solver SC/target/release/anneal_obj --out OUT --objective current --lm bible --seed 0
python3.14 -B -s scripts/t1806_score.py D/t1806_bench TARGET OUT/TARGET.guess.jsonl
```

Manuscript, by section code and Currier language. It writes `D/t1809_readings/H_B_current_bible_s0.jsonl`:

```
nice -n 10 python3.14 -B -s scripts/t1809_decode.py voynich --section H --language B --repo REPO --bibles D/bible --dl D --solver SC/target/release/anneal_obj --objective current --lm bible --seed 0
```

The defaults are T844's frozen budget: 128 restarts x 500,000 moves, temper `8 10000 1.5`. No run here used them,
so their cost and the reading accuracy are not measured. A voynich file name holds section, language, objective, model
and seed only; give `--out` when changing anything else, or the earlier file is overwritten.

## Commands run

Each at `nice -n 10`, one process at a time.

| Command | Exit |
|---|---:|
| `scripts/t1809_run.sh build SC` | 0 |
| `scripts/t1809_run.sh control SC`, first run | 3 |
| `scripts/t1809_run.sh control SC` | 0 |
| `scripts/t1809_run.sh check1 SC` | 0 |
| `scripts/t1809_run.sh check2 SC` | 0 |
| `scripts/t1809_run.sh check3 SC`, two runs stopped by errors in the check script | 1, 1 |
| `scripts/t1809_run.sh check3 SC` | 0 |
| `scripts/t1809_run.sh check4 SC` | 0 |
| `scripts/t1809_run.sh unreadable SC` | 0 |

## What the plan got wrong

* **The control's expected words.** The plan says words are cut only at `all` and `end`. My hand-written answer for
  the toy cut one word at a doubtful space too. The first run therefore failed (`words_equal` false, 5 joined words
  against 6). The answer was corrected to follow the plan's rule, and no other bar moved. Read strictly, the first
  failure is a control-failed run; read by its cause, it is a wrong fixture. Both runs are committed.
* **Section names.** The plan and the issue say "herbal". The consensus writes codes (`H`). The first check 3 run
  found no row in `counts.csv` and stopped before printing a value.
* **Check 3 script.** The second check 3 run stopped on an indexing error in the glyph comparison, before printing.
* **Check 4** case (a) had five reruns (hash seeds 0 to 4) and cases (b) and (c) one each.
* **Unreadable words.** No planned check solved a stream holding them, so one smoke run was added on our own cipher
  (order 3, `llr`): 52 of 2,573 words read blank as intended. It is extra and was not in the plan.

## Limits

* The voynich path was solved only on our own cipher written in the consensus format. On the manuscript it was only
  loaded and segmented (check 3).
* Check 1 pins the true splits, so its .990 says nothing about blind reading.
* T1800 marked `solver_obj` not usable because its speed check failed, and T1802 marked the consensus not fit for use
  because its check 2 failed. The harness uses both; those two decisions are still the coordinator's.
