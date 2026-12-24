# Planted-control forecast for the edge-tuned copying-plus-junction test (exploratory)

Command: `python3.14 -B -s scripts/copyjunction_edge_forecast.py`, exit 0. Beta of T213's junction step (c 1) is the one of .25, .5, .75, 1, 1.25, 1.5, 2 whose median edge excess over seeds 1 to 3 is nearest the target's; the copying scribe (beta 0, c 1) and the scribe at that beta then write seeds 11 to 15 and are scored on the other 25 traits, a trait missed if missed in 3 or more of 5. Targets are texts from the scribe itself. No Voynich value was used.

| section, target, seed | beta picked | missed: copying / combined | reading |
|---|---:|---|---|
| B, combined, seed 97 | 1 | 10 / 2 | supported |
| B, combined, seed 99 | 1 | 8 / 2 | supported |
| B, combined, seed 101 | 1 | 7 / 2 | supported |
| B, copying, seed 97 | 0.25 | 2 / 5 | refuted |
| B, copying, seed 99 | 0.25 | 2 / 6 | refuted |
| B, copying, seed 101 | 0.25 | 2 / 8 | refuted |
| A, combined, seed 97 | 1 | 10 / 2 | supported |
| A, combined, seed 99 | 1 | 8 / 3 | supported |
| A, combined, seed 101 | 1 | 11 / 3 | supported |
| A, copying, seed 97 | 0.5 | 2 / 10 | refuted |
| A, copying, seed 99 | 0.5 | 2 / 7 | refuted |
| A, copying, seed 101 | 0.5 | 5 / 10 | refuted |

All 12 read as planted. Combined targets (beta 1) recover beta 1 at every seed.
