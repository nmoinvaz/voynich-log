# T1810 plan (issue #1418)

A build task. It has no verdict: it writes `results/t1810_forecast.md`. Only the T580 tune cipher and two decoys are
solved. No benchmark target and no manuscript text is read. Written and pushed before any value it judges.

Read before this file: counts only (`scripts/t1810_peek.sh`). The tune cipher cut to 23,000 words has 34,397 units,
one letter each. Timm's stored text has 10,832 words.

## Data

| Item | Source |
|---|---|
| Tune cipher | T580 B seed 900, `results/t587/t580_B_units.jsonl`, first 23,000 words, lines kept |
| Noise | `noisy()` of `scripts/t1806_bench.py`, name `t580tune`, rates from `results/t1806/noise.json` |
| Timm text | `dl/timm_gen/repo/executable/generate/generated_text.txt`, all 10,832 words, `#` lines dropped |
| Bible letter model | `bible_letters(dl/bible, "Latin", "tail")`, as T1801 |
| Domain letter model | `t1808_lm.domain_letters(dl, fold=False)` |

* The consensus file behind the T1806 rates is not read. Only the stored rates are.
* The T1808 corpus is not on this machine. `scripts/t1810_fetch.sh` fetches it from the URLs in
  `results/t1808/SOURCES.md` and checks each sha256. Macer is held out and is not fetched.
* The decipherer builds its own trigram model from a training string. The domain arm passes it the domain letters in
  place of the Bible letters. Chosen: the literal spelling, which keeps the alphabet of the Bible arms.

## Solver

`gibbs_t1801/` unchanged, no new option. Round 2's schedule and moves: T0 5, 1,000 annealing sweeps, 200 at
temperature 1, up to 50 argmax sweeps, 10 swap proposals per unit. The segmenter is `t618_solve.options` (whole word,
or one cut into prefix and suffix).

Restart seed: first 8 bytes of `sha256("1810-{arm}-{seed}-{restart}")`.

## Arms

| Arm | Cipher | Letter model | Solver seeds x restarts | Restarts |
|---|---|---|---:|---:|
| clean | tune cipher | Bible | 4 x 12 | 48 |
| noisy | noisy copy | Bible | 4 x 12 | 48 |
| shuffle | decoy: units shuffled within lines | Bible | 3 x 8 | 24 |
| timm | decoy: Timm text | Bible | 3 x 8 | 24 |
| small | tune cipher, first 10,832 words | Bible | 3 x 8 | 24 |
| domain | tune cipher | domain | 3 x 8 | 24 |
| gate_clean, gate_noisy | tune cipher, noisy copy | Bible | 1 x R | R each |

* **shuffle** (chosen): within each line, the units of one role are permuted among that role's slots
  (`random.Random("1810-shuffle")`, lines in order, roles P, S, U). Word shapes, unit counts per line and every unit
  are kept. The letter order is gone.
* **small** is not in the issue. Timm's text cannot reach the tune cipher's unit count, so the real solve is also run
  at Timm's word count. Timm is compared with `small`, shuffle with `clean`.

## Statistics, per restart

| Name | Definition |
|---|---|
| letters recovered, split match | `scripts/t1806_score.py`: `acc` and `split`, against the clean true words. j=i, v=u |
| success | letters recovered >= .5 |
| units | letters in the state's reading (unit tokens) |
| joint per unit | joint / units |

Joint per word and letter-model log-probability per unit are reported beside them. The shuffle arm is also scored
against its shuffled units' letters, as information. Timm has no truth.

## Controls, run and committed before any arm

| # | Control | Bar |
|---:|---|---|
| P1 | The clean problem at T1801's blind seed 5 restart 0 replays `results/t1801/round2/states/blind_seed5.txt`, and the T1806 scorer gives T1801's stored letters and split | state byte-identical; both values within 1e-12 |
| P2 | The domain model built from the fetched corpus at order 3, literal, against `results/t1808/models.sha256` | both hashes equal |
| P3 | The true units scored against the noisy copy's glyphs | letters and split 1.0 |
| N1 | The P1 state with the letters of its units in use permuted (`random.Random("1810-n1")`) | letters recovered < .15 |

A failed control stops the run: control-failed, no arm is run. Every restart must also pass: the letters of the scored
guess equal the letters the binary reports.

## Forecast rules

**Success rate.** k successes of n restarts per arm, p = k/n, with a 95% Clopper-Pearson interval.

**Gate dry run.** p_low is the lower p of `clean` and `noisy`. R is the smallest R with 1 - (1 - p_low)^R >= .95.
Then R restarts each on the tune cipher and the noisy copy at the `gate_*` seeds. The gate passes on a cipher when its
highest-joint state reads at least .5. The held-out task reuses these seeds for the tune ciphers.

* If one cipher has k = 0, no R exists for it: its gate is reported failed, and R comes from the other cipher.
* If both have k = 0, the gate is not run.
* R is capped at 96. Above that, 96 are run and the gate is reported as short of 95%.
* R at the lower ends of the intervals is reported and decides nothing.

**Strongest competitor.** The highest joint per unit of each decoy arm, against the highest of its real arm.
The margin a manuscript reading would need: the lowest joint per unit of any successful `clean` or `noisy` restart,
minus the highest joint per unit of `shuffle`. A reading of a text must beat that text's own shuffled decoy by at
least this. If it is zero or less, joint per unit does not separate a reading from a decoy, and that is the finding.

**Weakest effect.** 1 - .05^(1/R): the lowest success rate per restart at which R restarts still give 95%.

## Checks and reproducibility

* Every arm is run twice. All rows and every state report must be byte-identical.
* Problem files are built under `PYTHONHASHSEED` 0 to 4 and their hashes compared. The solver iterates no hash map.
* At most 4 processes at `nice -n 10`.

## Limits known in advance

* The noisy copy joins words. A joined word of three or more true units cannot be split right, so its ceiling is
  below 1.
* Joint per unit depends on a text's glyph set and word lengths, not only on whether it has a plaintext.
* One tune cipher. The rates say nothing about another cipher's tables or plaintext.
