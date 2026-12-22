# T526 plan: does running words together give the irregular word types?

## Hypothesis

The cipher's slot-regular type share sits near the Voynich's (about 50%) because the scribe now and then runs two words together (rate f), not because of the deck or the chart.

At the desk: the scribe draws a card for the table, copies the word for the next letters, and sometimes leaves no space before the following word. The joined word is rarely repeated and rarely fits Zattera's 12 slots.

## Runs

- Settings: A layout with q .50 (T515), B layout with q .70 (T509); r2, m .25, fixed card order, s 2, Latin plaintext (`vx.bible`, the first 60,000 words, Genesis on).
- f 0, .06 and .15; seeds 570 to 574. Only f varies within a section; the same seed pairs the runs.
- Second pairing: f 0, deck s 0 (Greshko) against s 2, same seeds.
- Scores: T518's `score` (slot-regular token and type shares) on the first N words, N = the Voynich section's token count; split share by `t252_joins.joins`.

## Controls, run first

1. T518's classifier on the saved T509 B texts, seeds 480 to 484, gives T518's row: medians 87.2 tokens, 52.7 types; ranges 86.9 to 87.3 and 52.0 to 53.5 (to the printed decimal).
2. The generator gives `results/t509`'s B text at f .06, seed 480, byte for byte.
3. The classifier gives the Voynich rows of T518: A 80.8 / 50.4, B 85.0 / 49.6.

If any fails, nothing new is scored and the verdict is control-failed.

## Decision rule (from the issue)

For each section take the median over the five seeds of the type share at f 0 and at f .15, s 2. Fall = share at f 0 minus share at f .15.

- Favored: the fall is at least 15 points in both sections.
- Refuted: the share moves less than 5 points (either direction) in both sections.
- Otherwise: undecided.

The deck pairing and the f .06 runs are reported and decide nothing. Token shares and split shares decide nothing.

## Falsifier and alternative

A type share that stays put when f goes from 0 to .15 falsifies the hypothesis. The strongest alternative is that the deck exponent sets the type share; the s 0 against s 2 pairing shows how far the deck moves it at f 0.

## Limits

The cipher settings were chosen earlier on other measures of these sections, so agreement with the Voynich's level is not an independent test. The paired change with f is what is tested.

## Saved texts

Only f .15, seed 570, A and B, with their layouts.
