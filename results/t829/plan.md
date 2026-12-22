# T829 plan

Committed before the gate, the placebo and the score. The rule is the filed one (issue #432, tasks.csv),
with Random(829). No real touching pair has been compared with its junctions held.

## Inputs

| Text | File | sha256 |
|---|---|---|
| ZL | ZL3b-n.txt | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| IT2a | IT2a-n.txt | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |

## Rule

Statistic: T806's D (E1 minus the mean of E2 and E3), 999 draws. Words are exchanged within page, first
glyph, paragraph-first line and last glyph.

| Per file | Condition |
|---|---|
| supported | D >= .035, D >= E1/2 and p <= .05 |
| refuted | D < .035 and p > .05 |
| undecided | otherwise |

The verdict is supported or refuted only if ZL and IT2a agree.

## Gate, 200 runs per arm per file

Every arm starts from words exchanged or redrawn, so no real neighbor survives.

| Arm | Plant | Bar on held test |
|---|---|---|
| match | T806's match plant at .095 | supported >= 160 |
| junction | each next word drawn from its page, odds set by the last glyph before it, free D .095 | free test calls it >= 160, supported <= 20 |
| nothing | exchange only | supported <= 20 |
| drift | T806's, .07 | supported <= 20 |
| line | T806's per-line level, .07 | supported <= 20 |
| shorten | T806's, F771's B slope | supported <= 20 |

Placebo: the held test on real words two lines apart, p <= .05 in neither file, else untestable.

## Fills the filed rule leaves open

1. A plant moves whole words, so each slot's glyphs stay with its length. Match, drift and line rank the
   words of each T806 cell by length onto the latent score.
2. The match and drift weights are tuned by T806's code on E1. E2 and E3 are zero in expectation under
   the match plant, so E1 .095 is D .095.
3. Junction plant: the odds are exp(tilt x a x b), where a is the mean residual length of words with the
   left word's last glyph and b that of words with the candidate's first glyph, both scaled to SD 1.
   Words are drawn with replacement from the page's eligible words. The tilt is found by bisection on
   the mean free D of 20 pilot texts.
4. "Called by the free test" is T806's D call: p <= .05 and D >= E1/2.
5. Placebo p is the held test's p for D.
6. Code check: the free test with T806's own draws must return results/t806/score.json's D exactly.
7. Certain spaces only: T817's pair filter, then the held test. IT2a marks no doubtful space.
8. A is beside. D held over D free is reported per file.

## Fixture

A made-up text with a tie in the middle of words is supported. One with no tie is refuted. One with a tie
only at the junction is called by the free test and refuted by the held test. Exchanges keep every slot's
first and last glyph, and the free cells equal T806's.

## Order

1. Commit this plan, the script and the fixture.
2. Run the gate and the placebo, then commit both.
3. Score only if the gate passes and the placebo is testable.
