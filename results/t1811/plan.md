# T1811 plan (issue #1419): a gibbs backend for the decode harness

Written and pushed before any value it judges. A build task: no verdict on the manuscript, no sealed target solved, no
manuscript text solved or shown. README.md reports each control and check as passed or failed.

## Units

| Unit | Source |
|---|---|
| Binary | `gibbs_t1801` built from main's source into `<scratch>`; neither it nor `solver_obj` is edited |
| Benchmark target | `~/Source/voynich-log/dl/t1806_bench/cipher/<name>.txt`, loader `t1809_decode.bench_lines` |
| Consensus section | `~/Source/voynich-log/dl/t1802_consensus/consensus.tsv`, loader `t1809_decode.voynich_lines` (cut at `all` and `end`). The issue's herbal B is section `H`, language `B` |
| Tune cipher | `results/t587/t580_B_units.jsonl` cut to 23,000 words as `t1806_bench.cut` does; cipher and truth written under `<scratch>` |

The consensus is built from the IVTFF files; this task reads the consensus, not the IVTFF files.

## Interface

`scripts/t1811_gibbs.py bench TARGET` or `voynich --section S --language L`, with t1809's `--repo --bibles --dl --out
--lm --consensus --splits` and `--gibbs BIN` (or `VOYNICH_GIBBS`). Guesses and readings are written by t1809's writers
in t1809's formats, plus `<name>.state.txt`, the binary's own report of the kept state.

| Setting | Default | Source |
|---|---|---|
| Problem | each word whole or in two parts, split prior .5, alpha 1, stop .5 | T1801 blind |
| Moves | 10 swap proposals per unit | T1801 round 2 |
| Schedule | T0 5, 1,000 annealing sweeps, 200 held, up to 50 argmax | `results/t1801/dev.json` |
| Restarts | seeds 3, 4, 5 with 4 restarts each (`--seeds`, `--restarts`) | T1801 round 2 |
| Restart seed | SHA-256 of `1801-<tag>-<seed>-<restart>`, tag `blind` (`--tag`) | T1801 round 2 |
| Result | highest joint over all restarts; a tie keeps the first | T1801 round 2 |
| Processes | 2 restarts at a time (`--workers`) | this Mac's budget |

Choices where the rule is silent:

* **Letter model.** Main's binary has no letter-model option: it reads the training text from its input and fits
  trigrams. `--lm` (`bible`, `domain-folded`, `domain-literal`, as in t1809) chooses that text. Nothing else is passed.
* **Unreadable words.** The binary has no unknown unit. A word holding anything other than glyphs is left out of the
  binary's input, so its neighbours become adjacent for the letter model, and is written with blank letters.
* **Pinned splits** (`--splits`) give one split per word and no split prior, as T1801's check 3 problem.

## Controls

| Control | Run | Bar |
|---|---|---|
| Positive, run and committed first | The tune plaintext's words under a one-to-one substitution (23 glyphs or fewer), splits pinned, default schedule and 12 restarts, through the backend's writers and `t1806_score.py` | acc >= .95 and split 1.0 |
| Negative | The same guess with letters rotated by one unit | acc < .2 |

If the positive control fails, the result is control-failed and checks 1 to 4 are not scored.

## Checks

| # | Check | Run | Deciding value and bar | Negative, must hold |
|---:|---|---|---|---|
| 1 | Written guess scores as the decipherer says | Tune cipher, true splits pinned, seed 3, 4 restarts | \|scorer acc - decipherer acc\| <= 1e-9 (`t1801_run.scored` on the kept state), and split 1.0 in both. The accuracy itself has no bar | letters rotated: differs by > .01 |
| 2 | Round 2's blind state reproduced | Tune cipher, blind, `--seeds 5 --restarts 1` | `t580.state.txt` equals `results/t1801/round2/states/blind_seed5.txt` byte for byte. The scorer's acc on the guess is within 1e-9 of round 2's kept .9078 | the same file differs from `blind_seed3.txt` |
| 3 | Input stream counts | Herbal B, problem built, not solved | consensus words, spaces `all`, `some`, `doubtful`, line end, and words in the stream (the binary's words plus the unreadable ones held aside) equal `results/t1809/check3.jsonl`; their glyphs in order equal the consensus column | cut at `some` and `doubtful` too: stream word count differs |
| 4 | One seed, same bytes | Reduced schedule (20 annealing and 5 held sweeps, seed 0, 4 restarts): (a) `t535` under `PYTHONHASHSEED` 0 to 4, (b) `pliny_noisy` with `domain-folded`, (c) the voynich path on a consensus file made from our own `t535` cipher, some words marked unreadable | every file of every rerun has the first run's SHA-256. The full-budget control and checks 1 to 3 are then run a second time and compared | seed 1: different output |

In (c), unreadable words must also be written blank.

## Abstain

A run that cannot be made (missing input, binary error) is reported as not run, not as passed. Bars do not move after
a value is seen.

## Not measured

No benchmark target is scored for accuracy, and `sealed/` is not opened. Check 4 reads only cipher files.
