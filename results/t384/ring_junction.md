# T384c: does the junction hold in text written around a circle?

**Question.** Hand 4 wrote rings of text on the cosmological and zodiac pages. Turning the sheet at word gaps would lift the pen, and T328 showed pen jumps break the junction. If he turned at gaps, the ring junction should weaken.

**Measure (rule posted on #28 before the run).**
- Per pair, PMI(last glyph, next first glyph) from a junction table fitted on other hands' paragraph text.
- Excess = mean PMI − its exact within-page shuffle expectation, in nats per pair.
- Ratio = ring / straight (hand 4's P and R lines), with a 1,000-draw page bootstrap.
- Controls: hand-1 pages split into ring- and straight-sized sets, 10 splits.
- Script: `scripts/t384_ring_junction.py`. Tables: `ring_junction_ZL3b.md` (control-failed run), `ring_junction_ZL3b_exploratory.md` and `ring_junction_IT2a.md`.

| Control | ZL3b | IT2a | Bar |
|---|---:|---:|---|
| Positive: 50% of junctions broken, upper bound < 1 | 9/10 | 8/10 | at least 8 |
| Negative: plain split, interval excludes 1 | 3/10 | 1/10 | at most 2 |

**Posted rule: control-failed.** ZL's negative control raised 3 false alarms. Hand-1 pages vary in junction strength, so plain split ratios run from .69 to 1.56, and a bootstrap over 15–20 pages is too narrow. IT2a passed and was scored. ZL was scored afterwards as exploratory.

| Hand 4 | Ring pairs | Straight pairs | Ring excess | Straight excess | Ratio (95%) | Status |
|---|---:|---:|---:|---:|---|---|
| IT2a | 1,525 | 601 | .184 | .215 | .86 (.62 to 1.20) | controls passed: holds by the rule |
| ZL3b | 1,552 | 607 | .225 | .238 | .95 (.74 to 1.27) | exploratory |

Hand 2's two ring pages, f85r2 and f86v4 (178 pairs), give ratios of .67–.68 against paragraph text on the same pages. That is two pages only, so descriptive.

**Verdict: control-failed under the posted rule. Both transcriptions point the same way: the junction holds in hand 4's rings, at 86–95% of its strength in straight lines.**
- A halving of the junction would have been seen in 8–9 of 10 control splits.
- So hand 4 did not lift the pen at many word gaps to turn the sheet. Either he wrote each ring at a changing angle, or he turned it seldom.
- This fits "the pen leads": the junction needs a moving pen, not a straight line.
- The weaker ratio in hand 2's two ring pages could mean that scribe turned the sheet more often. The sample is too small to say.
