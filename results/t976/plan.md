# T976 plan: do edge-glyph junctions alone give T951's unrestricted likeness? (#579, exploratory)

The rule is the one in #579. Seeds are `Random(f'976:{label}')`. The manuscript's N (.02484 ZL3b, .02525 IT2a) was seen before the design. No plant N has been computed.

## Fixed here before any run

- Lines: Currier B, ZL3b and IT2a, read as in T951 (`t951_run.voynich`). Units are `ch|sh|[a-z]`.
- N: T951's Pearson-residual statistic with targets free to share edge units. The 300 targets and 80 contexts are ranked once on the manuscript and kept for every order, so all orders share one within-line shuffle distribution.
- Pair weight J: one log weight per (last unit of left, first unit of right). Line weights: one each for the first and last unit of the line-first and of the line-last word, on lines of two words or more.
- Fit: each log weight starts at log((manuscript + .5) / (shuffle + .5)), where the shuffle count is the exact expectation. The .5 keeps unseen pairs off zero. Then 30 rounds add log((manuscript + .5) / (drawn + .5)), where drawn is the mean count of 4 draws.
- Draw: each line is shuffled, then gets 30 sweeps of swap proposals, one sweep being as many proposals as the line has words. Metropolis acceptance.
- Gate 1 (fit), per reading, on the 999 plants that will be scored: their mean excess MI of (last unit, next first unit) over 200 within-line shuffles is within 5% of the manuscript's; each line-edge unit share is within .01; the same 999 seeds at 60 sweeps give an excess MI within 5% of the 30-sweep one.
- Gate 2 (false alarm), per reading: 20 junction-only texts drawn from the fitted model. Each is refitted from scratch and compared with 99 plants. It is flagged if none reaches its N. At most 2 of 20.
- Gate 3 (power), per reading: the same, on 20 texts drawn with an added pair weight g T[class, class]. A type's class is its first unit and one of 3 random labels; T is standard normal. g is the smallest step of .1, up to 6, at which the mean N of the 20 texts exceeds that of the 20 gate 2 texts by .007. At least 16 of 20 flagged.
- Score: 999 plants per reading. p = (1 + plants with N >= manuscript N) / 1000.
- Call: control-failed if any gate fails, and the manuscript's plants are then not scored; supported if p >= .05 in both readings; refuted if p <= .01 in both; else undecided. Logged as exploratory.
- Beside, no call, same p: (a) pair weights on the last two and first two units, where a pair of such keys seen under 5 times in the manuscript uses its one-unit weight; (b) J plus one weight for adjacent words that are identical or one unit edit apart, fitted to the manuscript's count.
