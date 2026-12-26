# T1832 plan: blind `llr` solves of T1814's three Naibbe ciphers

Issue #1440. A build task that writes a forecast: no verdict. It reads only T1814's three development ciphers. No
held-out or benchmark cipher, no sealed target and no Voynich text is loaded, solved or scored.

## Ciphers, loader and build

| cipher | build (`scripts/t1814_prep.py`) | extra score |
|---|---|---|
| (a) | plain Naibbe, first 23,000 words | none |
| (b) | T469's `arm_words("undone", "kt")`: k and t merged, also p, f and line-final m | tokens of merged units |
| (c) | four shared units, T473's `shared_pairs` | tokens of shared units |

- `scripts/t1832_prep.py` runs T1814's hash phase and requires its output to equal
  `results/t1814/problems.sha256`. It writes each cipher's true units and letters to a folder outside the repo,
  then rebuilds the six cipher problems from those files and requires the same six hashes.
- Naibbe comes from voynich-research `controls/`. No IVTFF page is solved; T469's builder reads ZL3b line lengths
  and paragraph starts to cut Naibbe into lines.
- A cipher's glyph words are its units joined, cut in groups of 250, as T844 reads the tune cipher.
- `solver_obj/` as on main (F1884), built here with `CARGO_BUILD_JOBS=4 nice -n 10 cargo build --release`. The
  binary's sha256 equals `results/t1807/binary.sha256`.
- Search and letter model: T1807's, unchanged. Order-5 Latin letter model (the Latin Bible after its first 30,000
  words), mdl segmenter, lattice of all splits, split-move share 0.1, lambda 1.0, t0 2.0, t1 0.01, init noise
  0.001, `temper 8 10000 1.5`, 500,000 moves x 128 restarts, `objective llr`.
- `scripts/t1832_run.py` calls `t1807_run.job` with its cell loader pointed at one cipher. The text name, which
  seeds both the segmentation (`587-NAME-seg-mdl-K`) and the search (`587-NAME-mdl-K`), is `t1814-a`, `t1814-b`
  or `t1814-c`.
- At most 4 solves at once, `nice -n 10`.

## Solves

| set | splits | ciphers | seeds | solves |
|---|---|---|---|---:|
| positive control | chosen by the search | T580 tune cipher | 0 | 1 |
| blind | chosen by the search | a, b, c | 0, 1, 2 | 9 |
| true splits | the cipher's own, fixed | a, b, c | 0 | 3 |

## Statistics

Per blind solve: letters recovered (T587's count, `t610_solve.score`'s `acc_all`: right letter in a word split as
the cipher split it, `j`=`i`, `v`=`u`), split match (share of word tokens split as the cipher did), the reported
`llr` objective, and the objective gap to the truth-pinned state.

The **truth-pinned state** of a cipher is its true-splits solve at seed 0: splits fixed to the truth, letters
searched. Gap = found objective less truth-pinned objective; positive means the found state ranks higher.

Reported beside, with no bar:

- the same true splits with each unit given its commonest true letter, rescored without a search;
- for (b) and (c), letters recovered on merged or shared units, as T1814 counts them;
- per blind seed, the share of letters in words whose true split the lattice holds, a ceiling on that solve;
- chance, the share of the commonest true letter (.1164).

## Controls

Positive control, run first and committed before any cipher is solved:

| check | bar |
|---|---|
| P1. replay T1807's blind `llr` seed 0 on the tune cipher | state file byte-identical to `results/t1807/states/blind_llr_0.json` |

If P1 fails, the result is control-failed and no cipher is solved.

Negative control, after the solves: for each of the 9 blind states, permute the solved letters among the unit ids
1,000 times (`Random("t1807-null-llr-K")`, T1807's), keep the splits, and score. Bar: every state's null mean is
under .15, half the decode gate. If it fails, control-failed: the gate is not stated.

Checks on the scoring, each a stop if it fails:

- A blind solve's reported objective equals T844's `terms` on its returned state within 1e-6 relative
  (`t1807_run.job` asserts this).
- A true-splits solve's reported objective equals the same formula on its true stream within 1e-6 relative.

## What the forecast states

`results/t1832_forecast.md`, with all 3 seeds shown per cipher:

- **Gate dry run.** Per cipher, the median letters recovered of the 3 found states against .30. It passes at .30
  or more.
- **Strongest competitor.** The Gibbs decipherer's T1814 blind reads: .9932, .8949, .9444. Stated with each
  cipher's annealer median and the difference.
- **Weakest effect.** Three seeds separate a read from chance when the lowest seed is above .1164. The smallest
  median read that would do so with the spread seen is .1164 + (median - min). Both numbers are given per cipher.

Also: every solve's table, and the true-splits reads.

## Choices where the rule leaves a step open

- "Truth-pinned state" is the true-splits solve, as above. The commonest-letter state is the other reading; it is
  reported and decides nothing.
- "Separates from seed spread" is the lowest-seed rule above.
- The controls' bars are this plan's and the task message's. The issue names only the replay.

## Abstain and stops

- A cipher with a failed or missing blind solve is reported incomplete, with no median. Nothing is rerun with new
  seeds or settings.
- Stops, each reported as a bug: the solver exits non-zero, a hash does not match, a scoring check above fails, or
  a repeated solve is not byte-identical.

## Repeats and order

- The solver inputs of all 13 solves are hashed (without the letter model's temporary path) under
  `PYTHONHASHSEED` 0 to 4. If the five sets agree, no value depends on set order, and the solves run under seed 0.
- All 13 solves, the rescoring and the null run twice. State files and outputs must match byte for byte.

No bar changes after a value is seen.
