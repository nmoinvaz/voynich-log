# T1457 plan: independent recount of T421a (issue #1060)

Frozen before any count. Runner surface-laptop-4, one process, below-normal priority, Python 3.10 standard library.
Solver commit 73d38a1c (built, not used).

## Sources read before this plan

Issue #1060, `results/t421a/t421a.md`, the T421 row of `tasks.csv`, F470 (F471 and F087 rows seen beside it), and the
T421a lines of the closing comment on #46. Not read: `scripts/t421a_g_as_m.py`, its imports, `results/t421a/run.log`.

## Order

1. Push this plan.
2. Push `scripts/t1457_recount.py` and its blind counts, under the guesses below.
3. Read the reviewed code. Adopt its conventions where the report is silent, list each in the unstated-steps table,
   judge under them.

## Guesses for unstated steps (blind pass)

- Text: `ZL3b-n.txt` and `IT2a-n.txt` from `dl/ivtff`; paragraph (`P`) loci; layout from `$L`.
- Words: split at `.`, `,` and drawing gaps; `[a:b]` takes `a`; letters in `{}` kept; `@NNN;` one glyph; apostrophes
  dropped; a word with `?` or `*` is dropped, and the line-final word is the last word kept.
- Glyphs: `cth ckh cph cfh ch sh`, else one character.
- Features: glyph before the closer (`#` if none), first glyph of the stem (`#` if none), glyph count, words on the line.
- Model: add-0.5 naive Bayes per closer over the values seen in line-final words; no class prior.
- Candidates: final glyphs other than `g` with 40 or more line-final tokens in the cell.
- A+B: pages with `$L` A or B.
- Controls: draw the cell's `g` count without replacement, remove the drawn words from the models. `m` plant from `m`
  words; other source from one other candidate picked at random; own sign from the pooled words of all candidates but `m`.
- Pass: `m` plant wins at least .80, other source at most .10, own sign at most .20 (the last two are printed bars).
- Support: resample pages with replacement, refit, rescore `g`; 1000 draws. Controls: 200 draws.

## Tolerances

- Exact to the last printed digit: token counts, mean log-likelihoods, winners, per-feature winners, shares of tokens.
- Draw-based (support, control win rates, fit bar): |own - target| <= 4 * sqrt(SE_t^2 + SE_o^2) + half the last
  printed digit (.005 for a two-decimal value).
  - Share: SE_o = sqrt(p(1-p)/n_o). SE_t = SE_o * sqrt(n_o/n_t), with n_t the draws the reviewed code ran (report:
    1000 bootstraps, 200 control draws).
  - A share at 0, 1 or 1/(n+1) in either run: both SEs from pbar = (hits_t + hits_o + 1)/(n_t + n_o + 2).
  - Fit bar (5th percentile): SE_o is the standard deviation of the percentile over 1000 resamples of my plant values;
    SE_t = SE_o * sqrt(n_o/n_t).
- My seeds are strings starting `1457:`; the reviewed code's stream is not replayed for the judged run.

## Deciding rows

- Controls table: all six cells (n, `m` plant, fit bar, other source and true source named, own sign, pass call).
- Voynich table: all six cells (tokens, best four with LL, LL_m, winner, support, per-feature winners, reading).
- Line-final `m` after `a` or `o`: the 89% to 93% range.
- Calls: falsification clause met on pooled cells, `m` third or lower in every cell, the three verdict lines.

Reported but not deciding: the IT2a split of ZL's `g`, the layout table, the other glyph-before shares, and the
exploratory aligned-spot counts (13 of 21, 11 of 29).

## Verdict rule

- supported: every deciding value matches and the control outcomes and calls follow.
- refuted: a deciding value fails under the reviewed conventions, with a concrete case.
- undecided: a check cannot run.

If the logged values reproduce only under the loader as it ran when T421a was logged, judge under that loader and report
the committed loader's values beside them.
