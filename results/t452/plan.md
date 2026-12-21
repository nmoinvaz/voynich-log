# T452 plan: mixed Latin and vernacular (written before any scoring)

## Hypothesis
Currier A and B differ because the scribe mixed Latin function words with vernacular content words
in different shares (or in different vernaculars) in the two sections.

## Texts
- Latin Bible (first ~60,000 words, as `vx.bible`) aligned by verse id with the Italian and German Bibles.
- Function words: the fixed Latin list in `scripts/t452_mix.py` (`LATIN_FUNC`), fixed before any scoring.
  Vernacular function lists (`ITALIAN_FUNC`, `GERMAN_FUNC`) only define which vernacular words count as
  content; they are never inserted.
- Mix(vernacular, f): each Latin content token whose draw u < f is replaced by a content word of the same
  verse in the vernacular (proportional position within the verse). One draw per token, shared by every f
  and vernacular, so mixes are nested. Primary seed 452; seeds 453 and 454 are robustness runs.
- f grid, fixed: 0, .25, .5, .75, 1 (f = 0 is plain Latin). Vernaculars: Italian, German.
  Texts: Latin, It .25 .5 .75 1, De .25 .5 .75 1 (9).
- Baselines: Bible vs Pliny (plain), Timm's generator in both layouts, same-text A/B pairs.
- Poured into the Voynich A and B layouts with T448's `measures` (12 traits). A takes the stream from 0,
  B from word 30,000 (scorecard convention; T448 used 0 for both with a 60k Bible; this is a deviation,
  applied equally to the baseline Bible). Pliny and mixes use the same rule. Timm uses the whole stream in both.

## Mix pairs (fixed set, 48 ordered pairs, first text in A layout, second in B layout)
- same vernacular, two different f (f = 0 included): 20 per vernacular = 40;
- same f in {.25, .5, .75, 1}, the two vernaculars, both orders: 8.

## Measurements
- Voynich A-B trait differences d_k = V_B - V_A for the 12 traits (drift uses rho).
  Band w_k = max(.25 |V_A,k|, FLOOR_k) (scorecard floors; MF, CV, R_last .03; drift rho .05).
  Rank by |d_k| / w_k. The 6 largest are the target directions.
- A pair reproduces trait k if sign(M_B - M_A) = sign(d_k) and |M_B - M_A| >= FLOOR_k.
  Pair score = number of the 6 target traits reproduced.
- Glyph-bigram JSD between A and B (bits; within-word bigrams with word edges, over the poured layouts).
  Reported next to Voynich's value; supplementary only, not part of the rule.
- Baseline score: Bible (A) vs Pliny (B) and Pliny (A) vs Bible (B); the baseline is the better of the two.

## Decision rule (fixed)
- Controls first. f = 0 stream identical to plain Latin (and to T448's Bible stream); at f = 1 every
  Latin function token is unchanged, >= 97% of content tokens are replaced and each replacement is a content
  word of its own verse; realized shares at .25/.5/.75 track f. Any failure: report, do not score.
- Favored: some mix pair scores >= 4 of 6 and more than the Bible-vs-Pliny baseline.
- Refuted: no mix pair scores more than the baseline.
- Otherwise undecided.
- Qualifiers (reported, not part of the rule): (a) pairs beating Timm's A-vs-B score ("over the strongest alternative",
  Timm's generator: one text in two layouts); (b) the same-text pairs (X in A, X in B), the layout-only floor;
  (c) number of the 48 pairs reaching >= 4, since 48 pairs get a better chance than the 2 baseline orders;
  (d) verdict under seeds 453, 454; (e) JSD of each pair against the Voynich's.
- Favor for the strongest alternative: a favored verdict is called "not specific" if Timm's A-vs-B score or the best same-text
  score is >= the best mix pair.
- Anything chosen after seeing results is labeled exploratory.

## Can the evidence deliver both outcomes?
Yes: the 12 traits move with vocabulary mix (types, one-edit, word-pair MI, R_last), so a mix pair can reproduce
or miss the target directions. Limit: the traits that dominate Voynich A-B (edge, R, halves) are glyph-level
structure that Latin mixes did not reproduce in T448 even in size, so the direction test may be capped by
layout/sampling noise; the same-text floor in (b) measures that.
