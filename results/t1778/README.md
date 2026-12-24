# T1778: do the junction models match the Voynich glyph by glyph?

**Verdict: supported.** T213 model 3 and T333 match both A and B, at every
statistic seed.

The match is weak evidence:

- The Naibbe control reaches rho .89 (A) and .63 (B), above the models' bar of
  .6. It has no junction step. The glyph ranking does not tell the models apart
  from it.
- J carries the decision: which glyphs fall below the space. T213 and T333 get
  their space memory from the Voynich's own junction counts.
- No model was run with the junction off.

![U_g over U_space per glyph](glyph_memory.svg)

## Gate (passed on medians)

Bars: IT2a rho >= .8 and J >= .7. Naibbe must not reach rho >= .6 and J >= .5.

| compared | shared | rho | J | J, own sets | matching seeds | verdict |
|---|---:|---:|---:|---:|---:|---|
| IT2a A | 6 | 1.00 | 1.00 | 1.00 | 3 of 5 | pass |
| IT2a B | 9 | 1.00 | 0.83 | 0.83 | 5 of 5 | pass |
| Naibbe, ZL3b A | 6 | 0.89 | 0.00 | 0.00 | 0 of 5 | pass |
| Naibbe, ZL3b B | 9 | 0.63 | 0.00 | 0.00 | 0 of 5 | pass |
| ZL3b A against B (not deciding) | 6 | 0.71 | 0.67 | 0.33 | 5 of 5 | match |

**The gate depends on the plan's choice of medians.** IT2a A matches at only 3
of 5 seeds: at 1775 and 1778 J is .50 and .67. Had the gate needed every seed,
as T1774's did, the verdict would be control-failed. The cause is ZL3b A's
glyph `a`, .0409 against a space of .0393, so it crosses the space by seed.

The Naibbe control passes on J alone. Its space carries no memory, which
explore.md already showed.

## Models

Bars: rho >= .6, J >= .5, at least 5 shared glyphs. ✗ marks a miss.

| model | section | shared | rho | J | J, own sets | below the space: model | below: ZL3b | matching seeds | matches |
|---|---|---:|---:|---:|---:|---|---|---:|---|
| T213 | A | 6 | 1.00 | 0.67 | 0.40 | a ch k | ch k | 5 of 5 | yes |
| T213 | B | 9 | 0.93 | 0.83 | 0.83 | a ch k l t | a ch d k l t | 5 of 5 | yes |
| T333 | A | 6 | 0.94 | 0.67 | 0.67 | a ch k | ch k | 5 of 5 | yes |
| T333 | B | 9 | 0.72 | 0.83 | 0.83 | a ch k l t | a ch d k l t | 5 of 5 | yes |
| T335 (not deciding) | A | 6 | 0.77 | 0.00 ✗ | 0.00 | a | ch k | 0 of 5 | no |
| T335 (not deciding) | B | 9 | 0.98 | 1.00 | 1.00 | a ch d k l t | a ch d k l t | 5 of 5 | yes |
| T486 | A | 5 | 0.90 | 0.33 ✗ | 0.25 | a ch e | ch | 1 of 5 | no |
| T486 | B | 8 | 0.88 | 1.00 | 0.83 | a ch d k t | a ch d k t | 5 of 5 | yes |

- **J's other reading changes one section.** On each text's own eligible
  glyphs, T213 A has J .40 and fails. T333 still matches both, so the verdict
  stands.
- **T486**, with a chart drawn up without junction counts, matches B (rho .88,
  J 1.00) and misses A on J.
- **T335** (not deciding) has the closest B match and no A match.
- **A is a small test.** It ranks 5 or 6 glyphs. A random ranking of 6 reaches
  rho .6 with probability .12.

## U_g per glyph

Medians of five statistic seeds. - marks a glyph with fewer than 1,500 triples.

| section | glyph | ZL3b | T213 | T333 | T335 | T486 |
|---|---|---:|---:|---:|---:|---:|
| A | space | 0.0393 | 0.0506 | 0.0559 | 0.0383 | 0.0624 |
| A | ch | 0.0265 | 0.0216 | 0.0290 | 0.0695 | 0.0359 |
| A | k | 0.0292 | 0.0323 | 0.0109 | 0.0447 | - |
| A | a | 0.0409 | 0.0334 | 0.0471 | 0.0353 | 0.0598 |
| A | e | 0.0971 | 0.0631 | 0.0690 | 0.1111 | 0.0488 |
| A | o | 0.1366 | 0.0953 | 0.1552 | 0.1568 | 0.1114 |
| A | i | 0.3932 | 0.3125 | 0.1703 | 0.2769 | 0.5669 |
| A | d | - | 0.0134 | 0.1219 | - | 0.0962 |
| A | t | - | 0.0415 | - | - | - |
| B | space | 0.0783 | 0.0445 | 0.0669 | 0.0761 | 0.0447 |
| B | a | 0.0305 | 0.0199 | 0.0467 | 0.0334 | 0.0341 |
| B | l | 0.0357 | 0.0219 | 0.0340 | 0.0435 | - |
| B | t | 0.0376 | 0.0367 | 0.0123 | 0.0550 | 0.0013 |
| B | k | 0.0417 | 0.0347 | 0.0172 | 0.0557 | 0.0398 |
| B | ch | 0.0535 | 0.0328 | 0.0319 | 0.0685 | 0.0429 |
| B | d | 0.0749 | 0.0571 | 0.1242 | 0.0589 | 0.0393 |
| B | e | 0.0938 | 0.0583 | 0.0762 | 0.0966 | 0.0766 |
| B | i | 0.2056 | 0.1142 | 0.1724 | 0.1508 | 0.2755 |
| B | o | 0.2240 | 0.1281 | 0.2262 | 0.2131 | 0.1913 |

## Commands

| command | exit |
|---|---:|
| `python3.14 -B -s scripts/t1778_chance.py` | 0 |
| `python3.14 -B -s scripts/t1778_gate.py` | 0 |
| `PYTHONHASHSEED=0 nice -n 10 python3.14 -B -s scripts/t1778_chain.py` | 0 |
| `PYTHONHASHSEED=4 nice -n 10 python3.14 -B -s scripts/t1778_chain.py` | 0 |

The chain runs the gate, the scores and the graph. Both runs give
byte-identical outputs. No text was regenerated: each matches its SHA-256 in
results/t1774/gen.json.

## Where the plan fell short

No bar or value changed after it was seen. The plan judges the gate on medians
and did not weigh a glyph sitting on the space. Both readings are above.

## Files

- plan.md: rule, controls, texts.
- gate.md, gate.json: controls, with per-glyph values at each seed.
- score.md, score.json: models, with per-glyph values at each seed.
- glyph_memory.svg: the graph.
