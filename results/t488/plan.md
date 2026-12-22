# T488 plan: repeat screen with banded two-sided tests and a types gate

Fixed before any candidate was scored.

## The scribe
He has k signs for each plaintext unit. If he wrote that unit within the last W words, he writes the same sign again with probability p. Otherwise he picks one of the k at random. One Voynich word stands for one unit. The respelling code is T471's (`t471_repeat_habit.respell`).

## Hypothesis
With this habit, some of 108 languages x 5 schemes (word, letter, chunk 1-2, chunk 2, chunk 3) matches the Voynich's word-type count and its repeat profile at lags 1-10.

## Measures
- Types per 10k words: `t471_repeat_habit.types10k` (mean over full 10,000-word blocks).
- Same-word ratio over the within-page (300-word) shuffle, pooled in three bands: lag 1, lags 2-4, lags 5-10.
- Voynich A and B: paragraph words from `repeat_screen.voynich_by_language`.
- Bible candidates use `repeat_screen.schemes`, so each is capped at 60,000 units. Respelling seed 1.
- Grid: k in {1, 2, 4, 8, 16, 32, 64, 128}; p in {.3, .6, .8, .95}; W in {2, 5, 10, 20} (k = 1 is a single point). T471 stopped at k = 16; the larger values keep the types gate from being an artefact of the grid.

## Step 1: types gate
A grid point passes if its types per 10k are within 25% of Voynich A and also within 25% of Voynich B. A pair with no passing point is out and gets no lag test. A pair with under 10,000 units is untestable. The number removed is reported for the k <= 128 grid and for T471's k <= 16 grid.

## Step 2: positive control
- Planted languages: Latin, Arabic and Tagalog (two non-European). Plant: 2-letter chunks, k = 8, p = .8, W = 10.
- The planted text starts at Bible word 60,000, past everything the candidates use. 20 replicates of consecutive, non-overlapping windows of |A| + |B| units; respelling seed 100 + i. The first |A| units are the fit part, the rest the held-out part.
- Candidates: the 5 schemes of the same language. The full rule is applied with the plant's own A and B as targets, types gate included.
- Fit: among gate-passing points, the least sum over the three bands of squared log(model / A), ratios floored at .01.
- Survive: at that point, each band within |log(model / B)| <= tol, and types within 25% of B.
- Tolerances: one per band, each from {.05, .10, .15, .20, .25, .30, .40, .50, .60, .80, 1.00}.
- A triple qualifies if, in every planted language, the true pair (chunk 2) survives in at least 16 of 20 and each of the other four schemes survives in at most 4 of 20.
- Among qualifying triples take the largest margin, min over languages of (true - 16, 4 - worst wrong); ties go to the smallest sum of tolerances.
- If no triple qualifies, the verdict is control-failed and the 108 Bibles get no lag test.

## Step 3: screen (only if the control passes)
108 Bibles x 5 schemes, gate-passing points only. Fit on Voynich A, judge on Voynich B with the frozen tolerances and the types test. Survivors are listed for the solver. Refuted if there are none.

## Abstention
Control-failed if step 2 fails. Untestable pairs are listed, not counted as excluded.
