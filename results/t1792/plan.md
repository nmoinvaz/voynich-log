# T1792 plan: copying scribe with a junction step

Written before any value it judges was computed. Seen beforehand: `results/copyjunction_forecast.md` (seed 99 planted targets, no Voynich value).

## Question

Does a copying scribe whose previous word's last glyph picks the next first glyph match more held-out Voynich traits than copying alone or the junction step alone?

## Code and data

- `scripts/copyjunction.py` at faf679ab, imported, not edited (`git diff faf679ab` on it is empty).
- Generator: T286 near-the-pen fabriquer (L 60, v 0.8), T287 settings, plus the junction step. `beta` weights the junction, `c` scales same-page copying.
- S79 modules and bands: `~/Source/voynich-research/research/2026-12-19-fabrication`, read only.
- Manuscript: ZL3b-n.txt (sha256 bf5b6d4a…). The copy in `dl/ivtff` and the one the loaders read in `voynich-research` are identical.
- Targets for the manuscript: `scorecard.structure(section)`. S79 traits use the section's interval in `INTERVALLES2.json`.

## Units

- Section: Currier B (deciding), Currier A (beside).
- Model: a grid cell (beta, c). Beta 0 to 3 in steps of .5, c 0, .5, 1, without (0, 0): 20 cells.
- Families: combined (beta > 0, c > 0), copying only (beta 0), junction only (c 0).
- Traits: the 26 of `copyjunction.FAMILIES`. `copyjunction.TUNE` and `TEST` hold 13 each (seed 1792).

## Procedure, per section and target

1. Every cell writes seeds 1 to 3. Its fit is the mean number of missed tune traits.
2. In each family take the cell with the lowest fit. Ties go to the lower (beta, c).
3. Each picked cell writes seeds 11 to 15. A test trait is missed if missed in at least 3 of the 5.
4. M is the number of test traits missed.

A trait is matched as in `copyjunction.match`.

## Decision rule (Currier B)

- Supported: M_comb ≤ min(M_copy, M_junc) − 2.
- Refuted: M_comb ≥ min(M_copy, M_junc).
- Otherwise undecided.

## Controls

The target is a text from the scribe itself at seed 98. S79 bands keep the section's width, centered on the target's value. The other bands sit around the target's values. S keeps its fixed bar of .25.

| Control | Target (beta, c) | Pass bar in B |
|---|---|---|
| Positive: combined | (2, 1) | supported |
| Negative: copying only | (0, 1) | not supported |
| Negative: junction only | (2, 0) | not supported |

All three must pass. A runs the same three targets, reported beside; it does not gate.

Before the gate, `copyjunction.self_test` runs for A and B: beta 0 reproduces `t286_near_pen.fabriquer`.

## When to abstain

- A self-test fails: stop and report.
- The B gate misses any bar: control-failed. No model is held against the manuscript.
- The B gate or the B manuscript verdict changes with the hash seed (below): control-failed for the gate, undecided for the manuscript.

## Choices the rule left open

- **Hash seed.** The S79 trait `sens_ordre_des_mots_ecart` (a test trait) depends on set order: `batterie.sens` hands its Monte Carlo draws to word pairs in set iteration order. It is computed in child processes with `PYTHONHASHSEED` 0 to 4, for the target and the models. Seed 0 decides. The verdict is recomputed under each seed. The archive code is not patched.
- **Undefined value.** A model value of None is a miss, as `match` does for G, S and U_space. A trait whose target value is None counts as missed for every model, and is listed.
- **Rounding.** Stored floats are rounded to 9 decimals, since float sums over sets can differ in the last bit between hash seeds.
- **Sharing.** A text written for a (section, cell, seed) is scored once per step and judged against all three gate targets.

## Runs

Python 3.14, standard library only, 2 worker processes at `nice -n 10`.

```
nice -n 10 env PYTHONHASHSEED=K python3.14 -B -s scripts/t1792_run.py selftest OUT
nice -n 10 env PYTHONHASHSEED=K python3.14 -B -s scripts/t1792_run.py gate OUT
nice -n 10 env PYTHONHASHSEED=K python3.14 -B -s scripts/t1792_run.py manuscript OUT
```

K is 0, then 1. The two runs' output files must be byte-identical.

## Beside, not deciding

All 26 traits for each picked model (test seeds), the fit table, A's results, and held-out miss counts.

## Limits known in advance

- The split holds out traits, not data. The junction step's weights come from the section it is scored on, so junction traits in the test half are partly fitted.
- A model text has one paragraph per page. The manuscript target keeps its paragraphs, which can move the line-reset trait.
- In the seed-99 forecast the true model missed about 2 held-out traits against its own target.
