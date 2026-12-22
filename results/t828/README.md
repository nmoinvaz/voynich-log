# T828: does the page-turn echo have a direction, at a gate with power?

Issue 431. Verdict: **refuted**, both readings with p above .10, both gates and both controls passed.

![D against the count needed for p .05](direction.svg)

The carry-over pair (foot of p against first of p+1) matched 25 times in ZL3b and the swapped pair matched 18 times, over the same 208 page turns. D is +7 (p .15). IT2a gives +6 (p .20) and ZL3b V1 gives +6 (p .21). A 5% plant is called in 996 and 964 of 1,000 copies, so a direction that size would have shown. A smaller one is not excluded: under T808's page orders D is +9 to +10 (p .06 to .09), beside the call and not a decision.

| Reading | Turns | F | R | D | Discordant | D needed at p .05 | p |
|---|---:|---:|---:|---:|---:|---:|---:|
| ZL3b V0 (decides) | 208 | 25 | 18 | +7 | 35 | 11 | .153 |
| IT2a (decides) | 207 | 24 | 18 | +6 | 36 | 12 | .204 |
| ZL3b V1, beside | 208 | 25 | 19 | +6 | 36 | 12 | .206 |
| ZL3b Table 14, beside | 208 | 26 | 17 | +9 | 33 | 11 | .083 |
| IT2a Table 14, beside | 207 | 26 | 17 | +9 | 35 | 11 | .085 |
| ZL3b Table 15, beside | 208 | 27 | 17 | +10 | 34 | 12 | .064 |
| IT2a Table 15, beside | 207 | 27 | 17 | +10 | 36 | 12 | .070 |

| Gate or control | ZL3b | IT2a | Bar |
|---|---:|---:|---|
| 5% plant called at .05 | 996/1000 | 964/1000 | at least 800 |
| Scramble called at .05 | 20/1000 | 21/1000 | at most 70 |
| Reversal flips D | exact | exact | exact |
| Timm, T795's 20 texts, 2,692 turns | D +295, p < .0001 | | D > 0 at .05 (already seen in T827) |
| Latin, 477 turns | D 0, p .58 | | not called |
| Within-page offset (info) | D +6, p .43 | D +4, p .46 | none |

Quire joins (17) match 0 forward and 1 swapped in ZL3b, 0 and 0 in IT2a. Splits by language and section are in `scores.csv` with no p; the B pages lean the other way (ZL3b B: D 0 of 12 discordant, IT2a B: -3).

Files: `plan.md` (frozen, `plan.sha256`), `gates.csv`, `controls.csv`, `scores.csv`, `verdicts.csv`, `logs/`, `direction.svg` from `scripts/t828_graph.py`. A rerun of `score` from a scratch folder gave byte-identical `scores.csv`, `verdicts.csv` and log.

`scripts/data_graphs.py` differs from the arriba skill's canonical copy at line 243 (the vendored one was not edited or reconciled).
