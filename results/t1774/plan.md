# T1774 plan: do the junction generators make a space that carries memory like a glyph?

Issue #1380. Written and pushed before any value it judges. The values in
explore.md are seen; no generator has been scored with this statistic.

## Statistic (frozen)

`scripts/t1774_stat.py` holds `mi`, `entropy` and `u` of
`scripts/t1774_explore.py` at dc1e8060, unchanged. `measure()` is the body of
`report()`, returning the values instead of printing them.

- Glyphs: `cth|ckh|cph|cfh|ch|sh|[a-z]` for the Voynich and the models;
  letters for Latin.
- U_space: (last glyph of a word, first glyph of the next word), within a line.
- U_g: (glyph before g, glyph after g), for every g inside a word.
- U: (MI - MI with shuffled y) / H(y), mean of 40 draws of 1,500 pairs.
- Eligible glyphs: at least 1,500 triples. S: share of them with U_g below
  U_space.
- cv: population SD over mean of word lengths in glyphs.

## Statistic seeds (chosen here)

The explore script shares one generator across all texts, so a value depends on
the texts before it. Here each text gets its own `random.Random(seed)`, at
seeds 1774 to 1778. A deciding S or U_space is the median of the five. cv,
word count and eligible count do not depend on the seed. Every seed is
reported, and so is any verdict that seed 1774 alone would change.

## Texts

- Voynich: `t1768_lib.voynich()`, keys "ZL A" and "ZL B" (dl/ivtff, SHA-256
  checked). IT2a is not used by the rule.
- Latin: `t1768_lib.sentences("Latin")`, all words, cut into lines of nine.
- Latin, e as space: the same letters joined, split at every e, lines of nine.

## Gate (before any model value)

All three must hold at every statistic seed, or the verdict is control-failed
and no model is generated or scored.

1. Positive: Latin with e as space has S >= .25.
2. Negative: real Latin has S <= .17.
3. ZL3b reproduces: U_space within .01 of .040 (A) and .078 (B).

Also run, not deciding: the explore script itself, to see that it still prints
explore.md's values.

## Models

Regenerated, never refit, by importing each script's functions. The setup
follows each script's `__main__`. The first registered seed decides.

| model | setting | seed | plaintext | reproduction check |
|---|---|---|---|---|
| T213 model 3 | beta 2, gamma 9 | 7 | as script | edge +.128 (A), +.116 (B); types 3,643, 4,004 |
| T333 | German W cfg of t241.json; rho 1 (A), .25 (B); lam 1.15, 1.3; phi 1, .05 | 7 | German | core misses 8 (A), 3 (B) |
| T335 | beta 1; gamma, sigma as T333; lam, phi as T333 | 7 | German | core misses 5 (A), 6 (B) |
| T466 | r2_q050_m025 | 461 | Latin | saved lines, byte for byte |
| T467 | j .5, s .4, jump | 455 | as script | saved lines |
| T486 | r2_j025_s02_jump | 455 | as script | saved lines |
| T530 | arm t530, r .05 | 590 | as script | saved lines |
| T544 | p_w .85, p_h .1 | 660 | as script | saved lines |
| T546 | half reading, p_f .95, p_o .1 | 680 | as script | saved lines |

Every model has A and B settings and is scored on both. T466's Italian run,
T546's cell reading and exploratory settings are not scored.

- A model's section must have at least as many words as
  `SC.words(SC.structure(L))`. If the deciding seed gives fewer, the lines of
  the next seed are appended until it does, and this is reported.
- A script that raises or needs missing data is listed as not run.
- A regenerated text that fails its reproduction check still decides. The
  mismatch is reported. If a saved text exists, it is scored too, and both
  readings are given if they differ.
- Set order: each model is generated under PYTHONHASHSEED 0 to 4. If the texts
  differ, all are scored and the spread reported; PYTHONHASHSEED 0 decides.

## Decision rule

A model passes a section if all hold, on the median values:

- S >= .25 with at least 5 eligible glyphs;
- U_space between half and twice ZL3b's median for that section;
- cv <= .40.

Fewer than 5 eligible glyphs, or fewer than 1,500 space pairs, is a fail.

- **supported**: at least one model passes both A and B.
- **refuted**: no model passes in any section.
- **undecided**: otherwise.
- **control-failed**: the gate fails.

The verdict covers the models that ran. Those that did not are named.

## Runs

Python 3.14, standard library only, at most 2 processes at nice 10. The whole
chain runs twice and the outputs must be byte-identical.
