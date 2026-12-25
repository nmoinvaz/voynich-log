# T1811 · A gibbs backend for the decode harness

[Issue 1419](https://github.com/nmoinvaz/voynich-log/issues/1419) · [Plan](plan.md) · [Controls](control.jsonl) ·
[Check 1](check1.jsonl) · [Check 2](check2.jsonl) · [Check 3](check3.jsonl) · [Check 4](check4.jsonl)

**Built. The controls and all four checks passed.** A build task: no verdict on the manuscript. No benchmark target was
scored for accuracy, `sealed/` was not opened, and no manuscript text was solved or shown.

## Checks

| Check | Value | Bar | Result |
|---|---|---|---|
| Positive control: one-to-one substitution, 12 restarts | acc 1.0, split 1.0 | >= .95 and 1.0 | passed |
| Negative control: letters rotated | acc .0312 | < .2 | passed |
| 1. Tune cipher, true splits, 4 restarts: scorer's acc against the decipherer's | .997064 and .997064, difference 0.0, split 1.0 | <= 1e-9, split 1.0 | passed |
| 1, negative: letters rotated | differs by .966 | > .01 | passed |
| 2. Tune cipher, blind, seed 5 restart 0: state against round 2's | bytes equal; acc .907754, split .956783, both as round 2 | equal; <= 1e-9 | passed |
| 2, negative: round 2's seed 3 state | bytes differ | differ | passed |
| 3. Herbal B input stream against T1809's counts | table below | all exact | passed |
| 4. Reruns: hash seeds 0 to 4 for case (a), one each for (b) and (c) | 7 of 7 byte-identical | all identical | passed |
| 4, negative: seed 1 | different output | different | passed |
| 4, unreadable words on our own cipher | 52 of 1,781 blank, every other unit has a letter | blank | passed |
| Every phase run a second time | jsonl of all five phases; guesses and states of the control and checks 1, 2 | all identical | passed |

In the positive control, 6 of the 12 restarts reached the kept joint.

## Check 3, herbal Currier B (section `H`)

| Count | Backend | T1809 |
|---|---:|---:|
| Consensus words read | 3,469 | 3,469 |
| Space after: all | 2,859 | 2,859 |
| Space after: some | 27 | 27 |
| Space after: doubtful | 205 | 205 |
| Space after: line end | 378 | 378 |
| Words in the stream (3,225 to the binary + 12 unreadable held aside) | 3,237 | 3,237 |

The stream's glyphs equal the consensus's in order. Reported only: 378 loci, 1,379 word types, 5,006 unit types offered,
26 glyph types. The problem was built and not solved.

## Using it

From the worktree root. `SC` is `<scratch>`, `D` is `~/Source/voynich-log/dl`, `REPO` is `~/Source/voynich-research`.
Build once with `scripts/t1811_run.sh build SC`; the binary is `SC/target/release/gibbs_t1801`.

Benchmark target (a name from `D/t1806_bench/cipher/`), then its score:

```
nice -n 10 python3.14 -B -s scripts/t1811_gibbs.py bench TARGET --repo REPO --bibles D/bible --dl D --gibbs SC/target/release/gibbs_t1801 --out OUT --lm bible
python3.14 -B -s scripts/t1806_score.py D/t1806_bench TARGET OUT/TARGET.guess.jsonl
```

Manuscript, by section code and Currier language. It writes `D/t1809_readings/H_B_gibbs_bible_s3-4-5.jsonl`:

```
nice -n 10 python3.14 -B -s scripts/t1811_gibbs.py voynich --section H --language B --repo REPO --bibles D/bible --dl D --gibbs SC/target/release/gibbs_t1801 --lm bible
```

The defaults are round 2's: seeds 3, 4, 5 with 4 restarts each, 1,000 + 200 sweeps, T0 5, 10 swaps per unit, 2
restarts at a time. Beside the guess or reading, `.meta.json` holds every restart's joint and `.state.txt` the kept
state. A voynich file name holds section, language, model and seeds only; give `--out` when changing anything else.

On this Mac, under other load, one blind restart of the tune cipher took about 4 minutes, so 12 restarts would take
about 25 minutes. The manuscript path was not timed.

## Commands run

Each at `nice -n 10`, at most 2 solver processes.

| Command | Exit |
|---|---:|
| `scripts/t1811_run.sh build SC` | 0 |
| `scripts/t1811_run.sh control SC` | 0 |
| `scripts/t1811_run.sh check3 SC` | 0 |
| `scripts/t1811_run.sh check1 SC` | 0 |
| `scripts/t1811_run.sh check2 SC` | 0 |
| `scripts/t1811_run.sh check4 SC` | 0 |
| `scripts/t1811_run.sh repeat SC` | 0 |

## Choices and limits

* **Letter model.** Main's `gibbs_t1801` has no letter-model option. `--lm` chooses the training text the backend
  sends; the model stays a trigram. `domain-folded` ran only at the reduced schedule, and `domain-literal` not at all.
* **Unreadable words** are left out of the binary's input, so their neighbours are adjacent to the letter model. The
  annealer backend keeps them as unknown slots.
* **A failed run looks like a good one** (F1889): when every restart misses, nothing in the output says so.
* **Main's binary only.** If a change to `gibbs_t1801` is merged, rebuild and rerun check 2.
* The manuscript path was solved only on our own cipher written in the consensus format.
* Checks 1 and 2 and the controls call the backend's solve and writers, not its command line, because the tune cipher is
  not a benchmark file. Check 4 runs the command line.
* Check 2's negative only shows that two stored states differ.
* No graph: the checks are equalities and counts.
