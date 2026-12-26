# T1821 part A plan (issue #1429): the fixed-key reader

Written and pushed before any value it judges. A build and development task: no manuscript text is read, split or
scored. The tune cipher and the planted controls are our own ciphers.

Part B (branch `runs/i1429-t1821b`) writes `results/t1821_forecast.md` and the degraded-key runs. This part writes only
`scripts/t1821_apply.py`, `scripts/t1821_transfer*`, `results/t1821/apply/`, `results/t1821/transfer.json`, and this
folder (`results/t1821/apply/`, as the runner template asks for plan and README).

## Units

| Unit | Source |
|---|---|
| Tune cipher | `results/t587/t580_B_units.jsonl`, as `t1801_run.Ctx` loads it: first 23,000 written words, glyph words, true letter per unit |
| Lines | the file's lines, each a list of words. The fit part is the first lines that hold at least 80% of the 23,000 words (18,400); the held-out part is every word after them. Cut at a line end, so the split is not exactly 80/20 |
| Letter model | T1801's: the `Latin` Bible tail (`t618_solve.bible_letters`), read from `<bibles>` = `dl/bible`; the binary fits trigrams on it |
| Problem | `t1801_run.problem` over glyph words with `t618_solve.options` (whole word or prefix plus suffix), split prior .5, alpha 1, stop .5: the T1801 blind problem as `t1811_gibbs.build` makes it |
| Run | a fit word list, the training text, and the binary's state file (`choice`, `key`, `letters`). Unit labels are not in the state file: they are rebuilt from the fit words by `t1801_run.problem`, which numbers units by first appearance |
| Binary | `gibbs_t1801` built from main's source into `<scratch>`; not edited |
| Scorer | `t610_solve.score` through `t1801_run.scored`'s call: a letter counts only where the word's split equals the true split (T587's metric); `acc_all` is the headline |

## The reader (`scripts/t1821_apply.py`)

Input: a run (fit glyph words, training text, state file) and new glyph words. Output: per new word its `[glyphs,
letter]` units, in `t1811_gibbs.reading`'s shape, and the letters string.

Rules where the issue leaves a step open, chosen here:

1. **Units.** A unit is usable when its label is in the rebuilt problem and its key is not -1.
2. **Word seen in the fit.** Take the fit's chosen split of that word type, unchanged.
3. **Word not seen.** Among `options(word)` keep the splits whose every unit is usable. Take the one with the highest sum of
   log relative unit counts, counts being how often the fit reading used each unit (every token of every word). Ties keep
   the earliest split in `options` order. This uses no new-text statistic.
4. **No usable split.** The word is read as blank (no letters) and scores as wrong. Its glyphs are kept so the stream
   rejoins.
5. The key is never changed by the new text.

## Controls

Positive control, run and committed before any transfer fit. It needs no new fit: it takes T1801's three kept round-2
blind states (`results/t1801/round2/states/blind_seed{3,4,5}.txt`) with the full tune glyph words they were fit on.

| # | Check | Pass bar |
|---|---|---|
| P1 | Reader on the fit text returns the state's `letters` string for each of the three states | byte for byte, all 3 |
| P2 | The rebuilt problem and state scored by the binary's `score` mode | joint equals the state's joint to relative 1e-9, all 3 (proves the unit numbering is the run's) |
| P3 | The reader's per-word reading rejoins to the input glyph words | equal, all 3 |

Negative controls:

| # | Check | Must hold |
|---|---|---|
| N1 | Same reader, key rotated one letter (index + 1 mod alphabet) on every used unit | share of positions equal to the state's letters < .2 |
| N2 | A state with the wrong number of keys or word types given to the reader | the reader raises, and writes nothing |
| N3 | Held-out read with the kept key's letters permuted among units (seed fixed in the script) | `acc_all` < .2 |

If P1 to P3 fail the result is control-failed and the transfer is not fit.

## Transfer

* Fit part: the lines described above, glyph words, blind problem.
* Schedule: `results/t1801/dev.json`'s chosen cell (T0 5, 1,000 annealing sweeps), 200 held sweeps at temperature 1, up
  to 50 argmax sweeps, 10 swap proposals per unit (T1801 round 2).
* Seeds 1, 2, 3. The issue's "at least 12 restarts each" is read per seed: **12 restarts per seed, 36 in all**. Restart seeds are
  `t1801_run.restart_seed("t1821a", seed, restart)`. A new tag keeps these streams apart from round 2's.
* Kept state: the highest joint over all 36; a tie keeps the first (seed, then restart order). Each seed's own best state is
  also read, to show spread.
* Run the binary 2 at a time under `nice -n 10`.
* Read the held-out words with the kept state through the reader, then score: held-out `acc_all`, and the fit part's
  `acc_all` from the same state, both by `t610_solve.score`. Also report `split_all`, `acc_fit`, the share of held-out tokens whose
  word type was in the fit, and `acc_all` over the tokens seen and unseen separately.

## Decision rule (where the issue leaves it open)

The issue sets no bar for this part. This plan borrows the confirmation's ratio from its rule (3): a held-out share must
reach .8 of the fit share. Applied to letters right:

| Verdict | Condition |
|---|---|
| control-failed | any of P1 to P3, N1 to N3 fails |
| undecided | the kept state's fit `acc_all` < .80 (the rule (1) power floor: the fit part is not read well enough to test transfer) |
| supported | held-out `acc_all` >= .8 x fit `acc_all` |
| refuted | held-out `acc_all` < .8 x fit `acc_all` |
| mixed | the kept state and any seed's best state fall on opposite sides of .8 |

Abstain (not run, not passed): a missing input or binary error.

## Repeat

After the scored run, the whole transfer is run a second time into a scratch folder and every output is compared by
`cmp`. Reading and scoring (the part with Python set or dict order) are also run with `PYTHONHASHSEED` 0 to 4 and
compared. Bars do not move after a value is seen.

## Not measured

No manuscript text. No bar on the benchmark. Nothing from `dl/` is committed.
