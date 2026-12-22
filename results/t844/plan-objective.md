# Plan: make the truth score best by changing the objective, not the search

Our own ciphers only; no Voynich text is solved. Follows T844 (commit `a5f210f8`).

## Premise

At the full 512M move-attempt budget the frozen temper search reaches states that read .07–.11 yet out-score the truth-pinned state by up to +12,234 nats on Pliny (T844 report, `results/t844/report.md`). The search is no longer the bottleneck: the objective's high-scoring region is a degenerate reading. This arm therefore changes the objective so the truth scores best, keeping the search fixed.

## The term

Current blind objective (one solve): `J = mean(order-5 LM log-prob per trigram window) - lambda * sum_l m_l * ln(m_l / (tot * q_l))`, `lambda = 1.0`.

A finite-order smoothed char LM is gameable by looping on a few high-probability contexts, which is what the degenerate states exploit. Add one orthogonal term that penalizes the resulting over-repetition:

    J' = J - mu * D_KL(p_hat_word || p_ref_word)

where `p_hat_word` is the emitted word-frequency distribution of the decoded text, and `p_ref_word` is a word-frequency model estimated from the same Latin corpus the LM trains on. A state that repeats a few high-frequency words gets a peaked `p_hat_word` and a large KL; real text has the natural Zipf spread and a small KL.

Fallback ladder, tried only if no `mu` makes truth win on the tune cipher:

1. distinct-trigram coverage floor — penalize reusing few trigram contexts instead of word-frequency KL.
2. word-unigram log-prob `-mu * sum_w p_hat(w) * ln p_ref(w)` (lexical coverage without the KL asymmetry).
3. a higher-order or word-level LM replacing the order-5 char LM, if the penalty terms all leave the degenerate attractor intact.

Keep the letter-concentration term; it already penalizes letter collapse and does not need changing.

## Tune-cipher gate (the only place truth steers anything)

On the tune cipher alone, before any held-out run, re-derive deterministically (same frozen search, same seeds) the returned state and the truth-pinned state for each of the three tune seeds, then evaluate `J'` on both. Sweep `mu`; the gate passes only if, at one `mu`,

    J'(truth-pinned state) > J'(returned state)   for all three seeds.

Record the chosen `mu` and objective as frozen (sha256 of the objective code + settings) before any held-out run. The method never sees truth except through this tune-only comparison, exactly as T844's tuning did.

## Held-out bars (unchanged from T844)

Freeze the modified objective plus its `mu` and the binary sha256, then run once x 3 seeds per held-out cipher (t535, t580 pliny) at <= 512M move-attempts, keeping the search identical (temper `[8,10000,1.5]`). Verdict:

- supported: median letter accuracy >= .60 in both held-out cells and the tune cipher.
- refuted: median < .30 in both held-out cells.
- otherwise undecided.

Report per-cell found-minus-truth-pinned again under the new objective, and the split-coverage diagnostic, so the reachable ceiling is visible.

## What this decides

If the modified objective makes truth score best on the tune cipher but the held-out search still reads < .30, the flaw is the objective's transfer to held-out ciphers, not its tune-cipher optimum, and objective patching is not worth continuing. If truth then wins on the held-out ciphers too, we have an objective the search can be trusted with, and the barrier falls to the search again.