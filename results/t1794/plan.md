# T1794 plan: T213's junction step at its registered strength

Written before any value it judges was computed. Seen beforehand: `results/copyjunction_fixed_forecast.md` (planted targets at seeds 97, 99, 101, no Voynich value), T1792's gate (`results/t1792/`), and the U_space figures quoted in issue #1400.

## Question

Does the copying scribe miss fewer Voynich traits with T213's junction step at beta 2 than without it?

## Code and data

- `scripts/copyjunction.py`, imported, not edited (`git diff faf679ab` on it is empty).
- `scripts/t156_161.py` at 7977b73d or later.
- `scripts/t1792_run.py` is imported for its text scoring, miss rule and `sens_ordre` replay. `scripts/t1792_sens.py` runs the replay.
- S79 modules and bands: `~/Source/voynich-research/research/2026-12-19-fabrication`, read only.
- Manuscript: ZL3b-n.txt (sha256 bf5b6d4a…). The loaders read the copy in `~/Source/voynich-research`. It is identical to `dl/ivtff/ZL3b-n.txt`.

## Units

- Sections: Currier A and Currier B. Both decide.
- Models, as (beta, c): copying (0, 1), combined (2, 1), junction only (2, 0). Nothing is tuned.
- Each model writes seeds 11 to 15 per section.
- Traits: all 26 of `copyjunction.TUNE` plus `TEST`.

## Traits and matching

`copyjunction.match` decides each one.

| traits | count | manuscript target | matched when |
|---|---:|---|---|
| S79 | 13 | the section's `INTERVALLES2.json` band | value inside the band |
| scorecard core | 9 | `scorecard.traits` of `scorecard.structure(section)` | `scorecard.match` |
| G | 1 | `t1789_lib.score` of the section's lines | within 25% |
| removed | 1 | same | within .10 |
| S | 1 | `t1774_stat`, median of 5 stat seeds | at least .25, whatever the target |
| U_space | 1 | same | half to twice the target |

`t1789_lib.score` reads the first 11,000 words of a text. This holds for target and model alike.

## Statistic

A trait is missed by a model if missed in at least 3 of its 5 seeds. M is the number of the 26 traits missed.

## Decision rule

Per section, the reading is:

- supported if M_combined ≤ M_copying − 2,
- refuted if M_combined ≥ M_copying,
- else undecided.

The verdict is supported if both sections read supported, refuted if both read refuted, else undecided. Junction only is reported beside and decides nothing.

## Controls (the gate)

The target is a text from the scribe itself. S79 bands keep the section's width, centered on the target's value. The other bands sit around the target's values. S keeps its fixed bar of .25.

| control | target (beta, c) | seeds | sections | pass bar |
|---|---|---|---|---|
| positive: combined | (2, 1) | 98, 100 | A, B | each reads supported |
| negative: copying only | (0, 1) | 98, 100 | A, B | each reads refuted |

The gate passes at 8 of 8. It is run and committed before any model is held against the manuscript.

Before the gate, `copyjunction.self_test` runs for A and B: beta 0 reproduces `t286_near_pen.fabriquer`.

## When to abstain

- A self-test fails: stop and report.
- The gate misses any of the 8: control-failed. No model is held against the manuscript.
- The manuscript verdict changes with the hash seed (below): undecided.

## Choices the rule left open

- **Hash seed.** `sens_ordre_des_mots_ecart` depends on set order. As in T1792, child processes compute it for target and models with `PYTHONHASHSEED` 0 to 4. Seed 0 gives the reported counts. Every reading is recomputed under each seed. The gate passes only if all 8 readings are as planted under all five. The archive code is not patched.
- **Undefined value.** A model value of None is a miss. A trait whose target value is None counts as missed for every model, and is listed.
- **Rounding.** Stored floats are rounded to 9 decimals.
- **Fixed and broken traits.** The step fixes a trait that copying misses and combined does not. It breaks a trait in the reverse case.

## Runs

Python 3.14, standard library only, 2 worker processes at `nice -n 10`. `scripts/t1794_run.sh STEP <scratch>` runs a step under `PYTHONHASHSEED` 0 and 1 and compares the outputs byte for byte. Seed 0's output is committed.

Steps, in order: `selftest`, `gate`, `manuscript`.

## Limits known in advance

- The junction step reads the section's own last-to-first ratio and the first glyphs written before each stem. Edge, R, S and U_space are partly built in.
- T287's settings were tuned on Currier B's S79 measures.
- A model text has one paragraph per page. The manuscript target keeps its paragraphs, which can move the line-reset trait.
- Models are not held to traits outside these 26.
