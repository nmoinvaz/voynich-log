## T1818 plan: let the Gibbs decipherer give one sign two letters (issue #1426)

Written and pushed before any value it judges. Our own ciphers only: no benchmark target and no manuscript text.

### Units and data

- **Unit:** a (role, glyphs) pair, as in gibbs_t1801. It is the "sign" of the rule.
- **Ciphers:** T1814's (a) plain and (c) four shared units, built by `scripts/t1814_prep.py`. Each is 23,000 words and 34,720 letters.
- **Loader:** that script. It reads voynich-research `controls/` and ZL line lengths, and the Latin Bible for the letter model. No Voynich word enters a cipher.
- **Shared units:** the four first units of T473's `shared_pairs`, 3,082 tokens of (c).
- **Problem files:** their sha256 must equal T1814's `results/t1814/problems.sha256`, under `PYTHONHASHSEED` 0 to 4.

### Model

gibbs_t1801's joint, extended. A key gives each unit one letter or two different letters.

| Term | Value |
|---|---|
| Letters | the trigram model over each token's own letter |
| Key | per role and letter restaurant, counted over (unit, letter) pairs: the old term when every unit has one letter |
| Splits | unchanged |
| Two-letter units | -100 nats for each unit holding two letters |

**Penalty: 100 nats, fixed.** It is never tuned. A unit shared by two letters with several hundred tokens should gain far more. The cost of naming a unit and its second letter, ln 400 + ln 23, is about 9 nats, so 100 leaves a wide margin against fitting noise.

### Search

gibbs_t1818 is a copy of gibbs_t1801. A solve has two stages.

1. **Stage 1:** gibbs_t1801's solve, unchanged, with round 2's settings (T0 5, 1,000 annealing sweeps, 200 at temperature 1, up to 50 argmax sweeps, 10 swaps per unit). One letter per unit.
2. **Stage 2:** from stage 1's state, with its own random stream. Word splits stay as stage 1 left them. Each sweep visits the units in random order:
   - a one-letter unit: resample its letter, then propose each other letter as a second one. Tokens first go to whichever letter the letter model prefers, then two argmax passes under the full joint. The best proposal is taken by the Metropolis rule. This is a search move, not an exact sampler.
   - a two-letter unit: resample each token's letter, resample each of its two letters, and propose dropping either.
   - stage 2 keeps the best state seen, then runs up to 50 argmax sweeps.

With two-letter units switched off, stage 2 does not run.

**Stage 2 schedule.** Start: T0 3, 100 annealing sweeps, 100 sweeps at temperature 1. Seeds 1 to 3 may change these three numbers only, judged by joint and never by letters recovered. Any change is committed before seeds 7 to 9 run.

### Restarts and result

| Cipher and splits | Seeds | Restarts per seed |
|---|---|---:|
| (c) true | 7, 8, 9 | 4 |
| (c) blind | 7, 8, 9 | 8 |
| (a) blind | 7, 8, 9 | 8 |

- **Restart seed:** `t1801_run.restart_seed("t1818-{cipher}-{mode}", seed, r)`.
- **Result:** per cipher and mode, the restart with the highest final joint over all three seeds. Truth never picks. Each seed's own best is listed, with no bar.

### Scores

| Value | Definition |
|---|---|
| Letters recovered | T587's count: right letter in a word split as the cipher split it; `j`=`i`, `v`=`u`. Here each token carries its own letter |
| Shared-sign letters | the same count over the tokens of the shared units |
| Two-letter units | units holding two letters in the final state |

The scorer must give T1801's `scored` value on a one-letter state.

### Controls, run first

| Control | Pass bar |
|---|---|
| Check 1: gibbs_t1818 with two-letter units off, on T1814's (a) blind result restart | report byte-identical to `results/t1814/states/a_blind.txt` |
| Positive: stage 2 alone on (c), true splits, from T1801's one-letter `reference` state | shared-sign letters >= .80 and all letters >= .98 |
| Negative: stage 2 alone on (a), true splits, from its `reference` state | at most 2 two-letter units |
| Recount: a Python joint of the positive control's final state | within 1e-6 relative of the binary's |

The reference state reads shared-sign letters at .5328 before stage 2. If any control fails, the verdict is `control-failed` and seeds 7 to 9 are not scored.

### Checks and decision rule

| Check | Bar |
|---|---|
| 1 | as above |
| 2: (c) true splits, seeds 7 to 9 | shared-sign letters > .5328 and all letters >= .945 |
| 3: (a) blind, seeds 7 to 9 | at most 2 two-letter units and letters >= .99 |
| 4: (c) blind, seeds 7 to 9 | reported with its shared-sign letters, no bar |

| Verdict | When |
|---|---|
| control-failed | check 1 or a control fails |
| supported | checks 2 and 3 pass |
| mixed | check 2 passes and check 3 fails |
| refuted | check 2 fails |
| undecided | a solve needed by check 2 or 3 fails or is missing. Nothing is rerun with new seeds or settings |

### Determinism

Every solve on seeds 7 to 9 runs twice and must give byte-identical reports. Scoring runs twice. A solver error stops the run.
