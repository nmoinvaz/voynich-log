# T1505 plan: recount of T700, item 11 (F and G by hand)

Written and committed before any count.

## Read before this plan

- results/t700/: README.md, plan.md, the F and G gate and score JSON, calibration.json, repro.json,
  explore_greedy_f.json. The directory listing also showed item 9 file names; none was opened.
- The reports of T434a and T434b (and their control and v1 files, summary.md), T389 (SUMMARY.md,
  verdicts.md) and T668 (plan.md, t668.md, the start of its ZL3b gate and score JSON).
- The task rows T389, T668, T678, T700, T1505 and findings F454, F455, F494 to F508, F779, F784.
- Module docstrings only of t434_load.py, t434a_lookahead.py, t434b_last_word_fill.py, t668_hands.py and
  t700_hands.py. They were needed: no report states the eligibility rules, the units or the pours in full.

No code of T700, T668, T434 or T389 was opened or run. Every target value was visible while the recount was
written, so "blind" means blind to the code. Unstated choices may be settled against the pooled values that the
T434a and T434b reports print (pair and line counts, pooled G and F, control rows).

## What is counted

Readings ZL3b-n and IT2a-n. Item 9 is taken as printed.

1. Lines. IVTFF page headers give $H, $L. Paragraph lines are loci of type P. Tokens split at . and ,
   comments removed, [a:b] read as a, <-> a drawing gap, <%> and <$> paragraph start and end. A line is clean when
   every token is a to z. Braces: both loaders (content kept, content deleted) are tried on the pooled counts; the
   one that gives T434's printed counts decides and the other is printed beside.
2. Groups: hands 1 to 5 by $H, and Currier A without hand 1. f115r ($H=@) and pages without $H are left out.
   Pooled values use all pages.
3. G: pairs of consecutive lines of one paragraph, both P0, clean, no gap, two or more words. Within-page OLS of
   len(k) on len+1 of the first and second words of k+1, len(k+1), len+1 of the last word of k. G = b2 - b1.
4. F: lines not paragraph-final, P0, clean, no gap, three or more words, with a full neighbour (k-1 or k+1 of the
   same paragraph, not final, clean, no gap). Within-page OLS of last-word length on its start and the mean
   neighbour length. F = -b(start).
5. 95% intervals: 1,000 page-cluster bootstraps.
6. Pours into a group's lines: width = (line length + U(0, m + 1)) x source mean word length / m, m the mean word
   length of the target lines. Greedy: add a word while it fits, at least one. Threshold: add words while the room
   left exceeds U(0, source mean word length + 1). Fit (K = 5): greedy, but when the next word does not fit, write the
   longest fitting one of 5 words drawn by frequency from the source words with the same first letter; else break.
   Streams run on from line to line and wrap.
7. Sources: Latin, Italian and German Bibles (dl/bible), Naibbe (the archive's naibbe_ciphertext.txt), Timm (the
   archive's timm_generated_text.txt), and the group's own words in order.
8. Bars: F, the mean of the Naibbe and Timm threshold and fit F on the group's lines. G, half the median G of the
   five greedy pours on them.
9. Plants: own-word pour, each line by the planted rule with probability s, else the other (G: threshold planted
   in greedy; F: fit planted in threshold). Half strength: s set on pooled ZL by bisection (mean of 20 draws) so the
   statistic is midway between the removed level and the manuscript's; for G the removed level is the median of the
   five greedy pours, for F the own-word threshold pour, as calibration.json's targets imply. Full: s = 1.
   Removed: s = 0. 20 draws each. Positive: G upper bound < bar; F lower bound > bar. Testable: 16 of 20 at half,
   in groups with 50 or more paragraph lines.
10. Call per statistic: untestable under two testable hands (1 to 5), shared if all testable hands are positive,
    one hand's if exactly one is, else mixed. Item 11: the testable keys' common verdict, mixed if they differ.

## Tolerances

- Line, pair and token counts: exact.
- Observed F and G (no draws), pooled and per group: |difference| < 5e-7 against a JSON value; against a value
  printed only rounded, equal at its last digit.
- Positive flags, testable flags, per-statistic and item calls: exact.
- Gate counts (of 20): |k_T - k_own| <= 4 sqrt(SE_T^2 + SE_own^2) + 0.5, SE = sqrt(p(1-p)/20), p = k/20. If either
  count is 0 or 20, both SE use pbar = (k_T + k_own + 1)/(20 + 20 + 2). The issue's rule, applied to counts
  (half the last printed digit of a count is 0.5).
- Draw-based reals (bars, interval ends): |difference| <= 4 sqrt(2) SE + half the last printed digit, SE the
  standard deviation over 20 independent repeats of my own draw (SE_T taken equal to SE_own). For JSON values the
  last-digit term is negligible.
- A value that depends on set order is run with PYTHONHASHSEED 0 to 4. My code iterates no sets.

## Deciding rows

Both readings: per group lines, n, F and G value, bar, interval ends, positive flag, half-strength gate count and
testable flag; pooled G and F; the per-statistic calls and the item 11 call. Full and removed counts, the
calibration values, the greedy-pour table and other prose numbers are compared and do not decide.

## Rule

Supported if every deciding value matches and the gate outcomes and item 11 call follow. Refuted if one fails,
with the case named. Undecided if a check cannot run.
