# T1795 plan: a junction step set on the edge excess alone

Written before any value it judges was computed. Issue #1403 fixes the rule.

## Question

Is the copying scribe closer to the Voynich with T213's junction step set so its edge excess matches the section's?

## Seen beforehand

- `results/copyjunction_edge_forecast.md`: planted targets at seeds 97, 99, 101. No Voynich value.
- T1794 (`results/t1794/`). Its copying scribe is this one: same texts, seeds 11 to 15, same targets. It missed 13 of 26 traits per section, edge among them. So M_copying on the manuscript is already known here: 12 of 25 in A and in B. Supported then needs M_combined ≤ 10 in both sections, refuted ≥ 12 in both.
- T1794 also saw beta 2: 19 misses in A, 16 in B. Edge excess was .334 and .392, against .119 and .225 for the manuscript and .061 and .064 for copying alone.
- T1794's gate used copying targets at seeds 98 and 100 too. The copying scribe missed 1 to 4 of 26 traits against them.
- No scribe at any beta below 2 has been held against the manuscript.

## Code and data

- `scripts/copyjunction.py`, imported, not edited (`git diff faf679ab` on it is empty).
- `scripts/t156_161.py` at 7977b73d or later.
- `scripts/copyjunction_edge_forecast.py` is imported for `pick_beta`, `BETAS` and the 25 traits.
- `scripts/t1792_run.py` is imported for text scoring, the miss rule and the `sens_ordre` replay (`scripts/t1792_sens.py`).
- `scripts/t1794_run.py` is imported for the reading and verdict functions.
- S79 modules and bands: `~/Source/voynich-research/research/2026-12-19-fabrication`, read only.
- Manuscript: ZL3b-n.txt, sha256 bf5b6d4a…. The loaders read the copy in `~/Source/voynich-research`. It is identical to `dl/ivtff/ZL3b-n.txt`.

## Units

- Sections: Currier A and Currier B. Both decide.
- Copying scribe: (beta 0, c 1). Combined scribe: (the picked beta, c 1).
- Each writes seeds 11 to 15 per section.
- Traits: the 25 of `copyjunction.TUNE` plus `TEST` without `sc:edge`.

## Picking beta

Per section and target: beta is the one of .25, .5, .75, 1, 1.25, 1.5, 2 whose median edge excess over seeds 1, 2, 3 (c 1) is nearest the target's. Ties go to the lower beta. Edge excess is `scorecard.edge`. The manuscript's is that of `scorecard.structure(section)`.

## Traits and matching

`copyjunction.match` decides each one.

| traits | count | manuscript target | matched when |
|---|---:|---|---|
| S79 | 13 | the section's `INTERVALLES2.json` band | value inside the band |
| scorecard core without edge | 8 | `scorecard.traits` of `scorecard.structure(section)` | `scorecard.match` |
| G | 1 | `t1789_lib.score` of the section's lines | within 25% |
| removed | 1 | same | within .10 |
| S | 1 | `t1774_stat`, median of 5 stat seeds | at least .25, whatever the target |
| U_space | 1 | same | half to twice the target |

`t1789_lib.score` reads the first 11,000 words of a text. This holds for target and model alike.

## Statistic

A trait is missed by a model if missed in at least 3 of its 5 seeds. M is the number of the 25 traits missed.

## Decision rule

Per section, the reading is:

- supported if M_combined ≤ M_copying − 2,
- refuted if M_combined ≥ M_copying,
- else undecided.

The verdict is supported if both sections read supported, refuted if both read refuted, else undecided.

## Controls (the gate)

The target is a text from the scribe itself. Beta is picked on the target's edge excess, as above. S79 bands keep the section's width, centered on the target's value. The other bands sit around the target's values. S keeps its fixed bar of .25.

| control | target (beta, c) | seeds | sections | pass bar |
|---|---|---|---|---|
| positive: combined | (1, 1) | 98, 100 | A, B | beta 1 picked, and reads supported |
| negative: copying only | (0, 1) | 98, 100 | A, B | reads refuted |

The gate passes at 8 of 8. It is run and committed before any model is held against the manuscript.

Before the gate, `copyjunction.self_test` runs for A and B: beta 0 reproduces `t286_near_pen.fabriquer`.

## When to abstain

- A self-test fails: stop and report.
- The gate misses any of the 8: control-failed. No model is held against the manuscript.
- The manuscript verdict changes with the hash seed (below): undecided.
- The two runs differ in any byte: stop and report.

## Beside, not deciding

The beta picked, the edge excess at each beta, every trait's value and match for each model and section, and the traits the step fixes and breaks. A trait is fixed if copying misses it and combined does not. It is broken in the reverse case.

## Choices the rule left open

- **Hash seed.** `sens_ordre_des_mots_ecart` depends on set order. As in T1794, child processes compute it for target and models with `PYTHONHASHSEED` 0 to 4. Seed 0 gives the reported counts. Every reading is recomputed under each seed. A control passes only if it reads as planted under all five. The archive code is not patched.
- **Undefined value.** A model value of None is a miss. A trait whose target value is None counts as missed for both models, and is listed.
- **Rounding.** Stored floats are rounded to 9 decimals.

## Runs

Python 3.14, standard library only, 2 worker processes at `nice -n 10`. `scripts/t1795_run.sh STEP <scratch>` runs a step under `PYTHONHASHSEED` 0 and 1 and compares the outputs byte for byte. Seed 0's output is committed.

Steps, in order: `selftest`, `gate`, `manuscript`.

## Limits known in advance

- The junction step reads the section's own last-to-first ratio and the first glyphs written before each stem. R, S and U_space are partly built in. Beta is set on the section's edge excess, so edge is fitted and not scored.
- T287's settings were tuned on Currier B's S79 measures.
- Copying alone already matches U_space in A (T1794).
- A model text has one paragraph per page. The manuscript target keeps its paragraphs, which can move the line-reset trait.
- Models are not held to traits outside these 25.
