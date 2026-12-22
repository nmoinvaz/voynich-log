# T524: one cipher scribe for both sections

Written and committed before any run of this task (issue #140).

## Hypothesis

Currier A and B are one scribe doing one job. On the desk he has Latin, the Naibbe tables, one deck with a few cards heavily repeated
(s 2, fixed card order) and chart r2, which picks the next card from the glyph he last wrote. Now and then he writes two words as one
(f .15). B differs from A only in how strictly he follows the chart: q .70 against q .50.

## Settings (fixed, no fitting)

r2, m .25, s 2, fixed card order, f .15, q .50 (A) and .70 (B). T504's reader. Plaintext: Latin Bible, the first 56,000 letters of
`vx.bible` (the first 60,000 words, Genesis on). Seeds 550 to 554 in A and in B, poured into the A and B line shapes as in T515.

## Controls, before any scoring

1. The script reproduces T515's A seed 520 text (s 2, f .15) byte for byte.
2. The split measure gives Voynich A 33.2% and B 41.2%.
3. The scorer reproduces T509's B seed 480: split share, singletons, h2, edge excess and the three T448 traits it misses
   (word-pair MI, near-repeats, drift).
4. T504's reader recovers at least 99% of the plaintext letters on every one of the ten seeds.

If any fails, nothing is scored against the Voynich: control-failed.

## Measures, per section and seed

- `gates.py`: edge MI excess within lines, singleton share, H1 and h2, in characters and in glyphs. Line reset is listed beside them.
- Split share (T252): of the words written once, the share that split into two words each written five or more times.
- The 12 T448 traits against the same section of the Voynich.

## Decision rule

Each section is judged on the median of its five seeds, against its own Voynich section. "Within x%" is |cipher - Voynich| / Voynich.

- **Favored** if, in both A and B: split share within 25%, singletons within 10%, h2 within .15 bit in characters and in glyphs, edge
  excess within 25%, and T448 misses at most 4.
- **Refuted** if either section misses 7 or more T448 traits, or its split share is under half of Voynich's.
- **Otherwise** undecided.

H1 and line reset are reported and do not enter the verdict. Per-seed passes are listed; they do not change it.

## Limits

- s and f were picked on A's split share from 153 cells on seeds 520 and 521 (T515). Fresh seeds test that the pick does not depend on
  the seed. They do not test it on new manuscript data.
- h2 and edge excess have been seen at this setting on seeds 520 and 521. The T448 traits have not.
- A verdict covers this cipher, plaintext, chart and card order only. A pass shows the model is sufficient for these measures, not that
  the manuscript was made this way.
