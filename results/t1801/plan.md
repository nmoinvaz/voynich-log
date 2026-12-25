# T1801 plan (issue #1409)

A build task. It has no verdict: each of the issue's three checks is reported as passed or failed. No held-out cipher and no Voynich text is solved.

Written and pushed before any value it judges. The exact-posterior test below ran before this file was written. It judges none of the three checks.

## Data

| Item | Source |
|---|---|
| Tune cipher | T580 B seed 900: `results/t587/t580_B_units.jsonl` through `t587_adapter.convert`, first 23,000 words (34,397 letters) |
| Glyphs | `t423_halves_solve.G` (`cth`, `ckh`, `cph`, `cfh`, `ch`, `sh` are one glyph) |
| Letter model data | `bible_letters(dl/bible, "Latin", "tail")`, as T844: the Latin Bible after its first 30,000 words |
| Truth letters | the units file; compared after `j`→`i`, `v`→`u` (`O.NORM`) |

The issue names `t580_B_gen.json`. That file holds only counts; the words are in `t580_B_units.jsonl` beside it.

## Model (`gibbs_t1801/`)

A cipher word type takes one split. Each of its written words takes the same split: one whole unit `W`, or a prefix `P` then a suffix `S`. A unit is a role and a glyph string. Each unit in use maps to one letter.

```
joint = ln LM(letters) + sum over (role, letter) of the restaurant term + sum over words of ln prior(parts)
```

| Part | Choice |
|---|---|
| Letter model | trigram, each order backing off to the one below: `p_k(z\|h) = (c(hz) + 2 p_(k-1)(z\|h')) / (c(h) + 2)`, `p_1` add-one. The first two letters use `p_1` and `p_2` |
| Unit given role and letter | Chinese-restaurant cache, one per (role, letter), concentration 1 |
| Base distribution | `P0(string of L glyphs) = .5^L * G^-L`, `G` the distinct glyphs of the cipher |
| Split prior | two parts .5, one part .5. No prior on the cut: the units fix it |

The issue writes `P(unit | letter)`. This plan keeps one cache per (role, letter), since the split fixes the role. With fixed splits the split term is left out, and truth roles `U` and `B` count as `W`.

## Sampler moves

- **Unit move:** resample one unit's letter given everything else, over all its written words (Ravi and Knight's type sampling).
- **Split move:** take one word type out. Draw its split, together with the letters of the units no other word type holds, from the exact conditional: every cut times every letter assignment. A unit no word holds has no letter.
- **Sweep:** unit moves over all units in use in shuffled order, then split moves over all word types with more than one split, shuffled.
- **Schedule:** annealing sweeps with temperature falling geometrically from `T0` to 1, then 200 sweeps at 1, then up to 50 argmax sweeps from the best state seen.
- **Result:** of 4 restarts, the one with the highest joint. Truth is never used to pick.
- **Start:** random split per word type (blind), random letter per unit.

`gibbs_t1801/tests/exact.rs` compares the sampler at temperature 1 with the enumerated posterior of a 270-state problem (limit: total variation .01).

## Schedule choice, on a development cipher

`T0` and the sweep count are chosen on a cipher that no check uses.

- Plaintext: the Latin Bible from word 20,000, 34,397 letters. It does not overlap the tune cipher's plaintext; the run stops if it does.
- Tables: per letter 8 `U`, 4 `P` and 9 `S` strings of 1 to 4 glyphs from 20 glyphs, distinct within a role, picked with weight 1/rank.
- Words: one letter (`U`) or two (`P`, `S`), each half the time. Seed `1801-dev`.
- Solved with true splits. Grid: `T0` in {5, 20}, annealing sweeps in {1000, 3000}, 4 restarts each.
- Rule: take the cell whose best restart has the highest joint. A cheaper cell within 10 nats of it wins instead (fewer sweeps first, then lower `T0`).

The chosen cell is written to `dev.md`, then committed, before checks 2 and 3 run.

## Checks

| # | Check | Bar |
|---:|---|---|
| 1 | Joint the binary reports for a state against an independent Python computation (`scripts/t1801_score.py`: own letter model, `math.lgamma`) | largest relative difference <= 1e-6 |
| 2 | Positive control: one-to-one substitution of the tune cipher's plaintext, one symbol per word, no splits. Symbols shuffled with seed `1801-sub` | letters recovered >= .95 |
| 3 | Tune cipher with true splits given (roles and glyph strings), letters solved | letters recovered >= .90 |

- Checks 2 and 3 are decided by solver seed 0. Seeds 1 and 2 are reported beside it and decide nothing.
- Restart seed: first 8 bytes of `sha256("1801-{problem}-{seed}-{restart}")`.
- Letters recovered is `t610_solve.score`'s `acc_all` (T587's metric): a letter counts only where its word's split equals the true split and the letter is right.
- Check 1 states: the random starts of the substitution, true-split and blind problems; a blind state of the tune cipher after 100 sweeps (so split moves and new units are covered); and the final states of checks 2 and 3. It also requires the binary's decoded letters to equal Python's.

Order: check 1 on the states that exist before any solve; check 2, committed; check 3; check 1 again on the final states.

## Stops

- Check 1 fails: a bug. Stop and report.
- Check 2 fails: report `control-failed` and do not run check 3.
- No bar changes after a value is seen.

## Reproducibility

- Checks are run twice and the outputs compared byte for byte.
- The solver iterates no hash map. The problem files are built under `PYTHONHASHSEED` 0 to 4 and compared.
- At most 4 processes at `nice -n 10`.

## Diagnostic, decides nothing

The 100-sweep blind state used by check 1 also gets its letters recovered and split match reported, with seconds per sweep for the next task. A blind split can never match the 383 tune words that hold three units.
