# T1808 · Herbal, medical and recipe Latin letter models

[Issue 1416](https://github.com/nmoinvaz/voynich-log/issues/1416) · [Plan](plan.md) · [Sources](SOURCES.md) ·
[Controls](control.jsonl) · [Check 1](check.jsonl) · [Check 2](solve.jsonl) · [Table hashes](models.sha256) ·
[Build log](build.log) · [Corpus counts](corpus.jsonl)

**Built. Both controls and all three checks passed.** A build task: no verdict on the manuscript. No benchmark cipher
was solved and no manuscript text was read.

![Domain model's gain over the Bible model by order](margins.svg)

## Checks

`folded` writes v as u in both models and both texts; `literal` keeps the sources' spelling.

| Check | Value | Bar | Result |
|---|---|---|---|
| Positive control: Bible model wins on Bible held-out, 6 cells | +.178 to +1.131 bits | >= .05 | passed |
| Negative control: shuffled-letter domain model on herbal held-out, 6 cells | -1.199 to -.585 bits | < .05 | passed |
| 1. Domain model wins on herbal held-out, 6 cells | +.130 to +.881 bits | >= .05 | passed |
| 2. `solver_obj` objective against `objective_forecast.terms`, 24 solves | largest difference 1.8e-9 | <= 1e-6 | passed |
| 3. Two builds, and builds under hash seeds 0 to 4 | identical | identical | passed |
| Held-out 40-letter windows found in training | .0005 | <= .05 | passed |
| Domain 40-letter windows found in the excluded Pliny books | .0010 | < .01 | passed |

## Cross-entropy, bits per letter

Herbal held-out is 215,012 letters: a tenth of each source by whole chapters (132,778) and all of Macer (82,234). Bible
held-out is 159,003 letters. The domain model trains on 1,047,637 letters, the Bible model on 2,706,353.

| Spelling | Order | Herbal: domain | Herbal: Bible | Tenth: domain | Tenth: Bible | Macer: domain | Macer: Bible | Bible text: domain | Bible text: Bible |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| folded | 3 | 3.249 | 3.380 | 3.224 | 3.357 | 3.290 | 3.416 | 3.381 | 3.204 |
| folded | 4 | 2.886 | 3.379 | 2.824 | 3.333 | 2.986 | 3.452 | 3.388 | 2.750 |
| folded | 5 | 2.758 | 3.563 | 2.643 | 3.487 | 2.944 | 3.685 | 3.582 | 2.494 |
| literal | 3 | 3.263 | 3.393 | 3.236 | 3.376 | 3.307 | 3.421 | 3.401 | 3.203 |
| literal | 4 | 2.898 | 3.448 | 2.834 | 3.443 | 3.000 | 3.456 | 3.402 | 2.737 |
| literal | 5 | 2.781 | 3.662 | 2.660 | 3.641 | 2.976 | 3.696 | 3.618 | 2.487 |

## Using the models

A decode run calls `lm_from(t1808_lm.domain_letters(dl, fold))` in place of `lm_from(bible_letters(...))`, with `S.ORDER`
set. `fold=True` gives a 22-letter alphabet, `fold=False` 23. The built `.lp` tables and their JSON are in
`dl/t1808_corpus/models/`, not committed.

`objective_forecast.terms` reads `lm.order`, which `lm_from`'s trigram model (order 3) does not have. `t1808_solve.py`
sets it to 3 before calling `terms`. A decode run at order 3 needs the same line.

## What this does not show

* A better fit to held-out herbal text does not show that a decoder separates right from wrong readings by more. Nothing
  was decoded.
* The domain model is worse than the Bible model on Bible text at every order, and at order 5 is worse there than at
  order 3. It is trained on 2.6 times fewer letters. A run on Bible plaintext should keep the Bible model.
* Check 2 compares two computations of the objective on a 20,000-move search. It says nothing about reading accuracy.

## Where the plan and the issue differ or fell short

* The issue lists Pliny 20-27 as a source and also excludes every book T580 Pliny B uses. They are excluded. The
  models use Pliny 28-32 only.
* The issue does not say how to treat u and v. Celsus writes u only. Both readings are reported and they agree.
* The first run of check 2 stopped with `AttributeError: 'LM' object has no attribute 'order'` in `terms` at the first
  order-3 solve, before any value was printed. The one-line fix above was made in `t1808_solve.py`; no shared script
  was changed and no bar moved.
* The plan's sources are uneven: Celsus is 48% and Pliny 24% of the training letters. Regimen, Apicius and Walahfrid
  together are under 7%.
* Apicius is books 1-5, the part already on disk.

## Commands

From the worktree root, at `nice -n 10` with at most 2 processes. `D` is `~/Source/voynich-log/dl`, `B` is `D/bible`,
`OUT` is `<scratch>`. `ANNEAL` is `solver_obj` built with `cargo build --release -j2`, `REPO` is
`~/Source/voynich-research`.

| Command | Exit |
|---|---:|
| `scripts/t1808_run.sh control D B OUT` | 0 |
| `scripts/t1808_run.sh check D B OUT` | 0 |
| `scripts/t1808_run.sh corpus D B OUT` | 0 |
| `scripts/t1808_run.sh build D B OUT` (2 builds at once, `diff -r`, seeds 1 to 4) | 0 |
| `scripts/t1808_run.sh solve D B OUT`, first attempt (the `order` error) | 1 |
| `scripts/t1808_run.sh solve D B OUT` (2 solve runs and a replay of control, check, corpus, all identical) | 0 |
| `python3.14 -B -s scripts/t1808_plot.py` | 0 |
