# T471 plan: does a last-used-sign habit let any language reach the Voynich repeat profile?

Fixed before any scoring.

## The scribe
He has k signs for each plaintext unit. If he wrote that unit within the last W words, he writes the same sign again with probability p. Otherwise he picks one of the k at random. One Voynich word stands for one unit.

## Measure
- Same-word ratio at lags 1 to 10 over the within-page (300-word) shuffle: `repeat_screen.ratios`.
- Types per 10k words: mean number of distinct words over consecutive full 10,000-word blocks.
- Targets: Voynich A and B paragraph words from `repeat_screen.voynich_by_language`.

## Candidates
108 Bibles x 5 schemes (word, letter, chunk 1-2, chunk 2, chunk 3), as in `repeat_screen.schemes`. Candidate profiles use all units of the screen (up to 60,000), respelling seed 1.

Grid (64 points): k in {2, 4, 8, 16}, p in {.3, .6, .8, .95}, W in {2, 5, 10, 20}.

## Two stages
1. Screen: lag 1 >= 1.06 and lag 2 >= 1.17 at any grid point. This is the F001 bar. Pairs that fail at all 64 points are out.
2. Fit: only for pairs that pass. Choose the grid point with the least sum over lags 1-10 of squared log(model / Voynich A), ratios floored at .01.

## Rule (from the issue)
- A pair survives if, at the point fitted on A, all ten lag ratios are within 15% of Voynich B and types per 10k are within 25% of B.
- Refuted if no pair survives. Otherwise "survivors listed", for the solver later.

## Positive control (first)
- Planted text: Latin Bible words from word 100,000 on (not used by any candidate), 2-letter chunks, k=8, p=.8, W=10.
- It is cut to Voynich sizes: an A part (fit) and a B part (held out), and put through the full rule.
- 20 replicates: start offset i x 15,000 units, respelling seed 100+i.
- Pass: the true pair (Latin, chunk 2) survives in at least 16 of 20, and each of Latin word, letter and chunk 3 survives in at most 4 of 20.
- Chunk 1-2 is reported but does not gate, since half of its units are 2-letter chunks.
- Secondary, not gating: the same plant from Pliny (a different Latin text).
- If the control fails, the verdict is control-failed and no other language is scored against the Voynich.

## Abstention
A pair with fewer than 10,000 units has no types figure and is listed as untestable.
