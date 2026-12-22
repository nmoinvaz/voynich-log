# T831: do Voynich words hold repeated chunks (abab) beyond a glyph-chain null?

Issue #434. Plan: `plan.md` (frozen, `plan.sha256`). Seed `Random(f"831:{label}")`.

## Answer
No excess: the share of words with a doubled 2 or 3 glyph chunk is far below the null in both readings (Q .29, below all 1,000 null draws), so the supported call fails. By the filed rule the verdict is **undecided**: the refuted band (Q .90 to 1.10) does not cover a deficit of this size. The chain null also overpredicts squares in the Latin and Timm controls (Q .27 and .58 to .88), so a Q below 1 is not a Voynich-only trait.

## Acceptance
| Check | ZL3b | IT2a | Bar | Result |
|---|---:|---:|---:|---|
| Detector self-test | pass | pass | 8 of 8 | pass |
| Plant to 1.25 S0 called of 1,000 | 1000 | 1000 | >= 800 | pass |
| Scramble false alarms of 1,000 | 0 | 0 | <= 20 | pass |
| Reversal leaves S unchanged (simulation, manuscript) | exact | exact | exact | pass |
| 20 Timm texts called | 0 | | 0 | pass |
| Latin called | 0 | | 0 | pass |
| Latin plus plant called of 1,000 | 1000 | | >= 800 | pass |
| Q >= 1.25 and tail <= 10 | no | no | both | not supported |
| Q within .90 to 1.10 | no | no | both | not refuted |

## Scores (order-1 chain, 1,000 simulated corpora)
| Reading | Tokens | S | Null S0 | Q | Null draws at or above S |
|---|---:|---:|---:|---:|---:|
| ZL3b | 37,336 | .00745 | .02546 | .293 | 1000 |
| IT2a | 36,907 | .00764 | .02600 | .294 | 1000 |

The null's own spread is small (sd .0008 in S), so the 25% bar is about 30 sd above S0.

## Beside, no verdict
| Set | S | Null S0 | Q |
|---|---:|---:|---:|
| ZL3b, order-2 chain | .00745 | .01692 | .440 |
| IT2a, order-2 chain | .00764 | .01856 | .412 |
| ZL3b language A / B | .00768 / .00583 | .02354 / .02503 | .326 / .233 |
| IT2a language A / B | .00898 / .00588 | .02466 / .02553 | .364 / .230 |
| ZL3b word types | .02304 | .04305 | .535 |
| IT2a word types | .02300 | .04281 | .537 |
| Naibbe Pliny ciphertext | .00198 | .01451 | .137 |
| Latin Bible (control) | .00816 | .03067 | .266 |
| 20 Timm texts (controls) | .0226 to .0479 | | .58 to .88 |

![Q by text](squares.svg)

## Notes
- Plants sit on simulated corpora, not on the manuscript, so the manuscript S cannot help or hide a plant (lesson from T830). They check the pipeline and are easy by construction: the exact 1.25 S0 target is reached every time. The info row adds +25% of S0 on top of each draw's own S and is called in 520 and 507 of 1,000, as chance around the bar predicts.
- The stored Naibbe ciphertext has fewer squares than the Voynich (Q .14). A doubled plaintext letter becoming a repeated glyph group does not show at this level.
- The refuted band was set for an excess question. Reading the rule literally leaves an observed deficit undecided; I did not change the rule.
- Reversal on the manuscript was checked as equality of the per-token indicator only; the manuscript S was first computed in `score`.

## Ran
| Step | Exit |
|---|---:|
| reader | 0 |
| gates | 0 |
| controls 0/3, 1/3, 2/3, merge | 0 |
| score | 0 |
| rerun of gates, controls, score in a scratch folder: byte-identical | 0 |

Files: `gates.csv`, `controls.csv`, `scores.csv`, `beside.csv`, `verdicts.csv`, `squares.svg`, `logs/`. Scripts: `scripts/t831_squares.py`, `scripts/t831_graph.py`.
