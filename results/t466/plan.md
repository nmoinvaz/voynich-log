# T466 plan: junction-keyed Naibbe with an unfitted chart and an edge modifier

Written before any scoring.

## Hypothesis (the scribe's process)

The scribe has Greshko's six Naibbe tables, a card deck and a small chart drawn up before he started.
Before each word inside a line he looks at the last glyph he wrote. With probability q he takes the
table the chart gives for it, else he draws a card; at a new line he draws a card (T461's `fresh`).
Now and then he changes the closing glyph of the word he is writing for another closing glyph. The
chart then reads the glyph he actually wrote.

Plaintext: Latin Bible as in T461 (56,000 letters, seed 461). Italian only checks the chosen setting.
Tables, scribe, wrapping, gates and decoder are imported from T461.

## Charts (none derived from Voynich junctions)

Classes of the last glyph as in T461: l, n, r, y, other.

- `abc`: classes in alphabet order (l, n, r, y, then other) take alpha, beta1, beta2, beta3, gamma1.
- `r1` to `r5`: each class draws one of the six tables uniformly, Python seeds 4661 to 4665.

## Edge modifier

- Position: the final glyph only.
- Set F = {y, n, r, l, s}: the common closing glyphs he already puts at word ends, so an altered word
  still looks like a word. m is left out as the line-final form.
- With probability m, on a word ending in a glyph of F, he chooses uniformly among the other glyphs
  of F that the reader can undo, and writes that one. If none can be undone he leaves the word.
- "Can be undone": the altered word reads as nothing in the tables, and putting each glyph of F back
  gives exactly one reading, the original. Without this check about two thirds of replacements would
  read as another word or two ways (tables inspected, no Voynich scoring), and the key could not
  decrypt.
- So m is the rate of attempts. The share of words actually changed is reported.
- The modifier draws from its own random stream, so m = 0 reproduces T461 draw for draw.

## Grid (72 settings)

chart (6) x q (0.5, 0.8, 1.0) x m (0, 0.25, 0.5, 1).

## Controls (run and reported first)

1. Every setting, Latin, layouts A and B: the reader with the key recovers at least 99% of the
   plaintext letters. He reads a word from the tables; if it reads as nothing he tries the glyphs of
   F in the last place and takes the single reading. Also reported: the same without knowing the
   modifier (should fall as m rises). The same 99% check runs on Italian for the chosen setting before
   it is scored.
2. m = 0 with T461's fitted chart, q .5, gives T461's `tab_q050_fresh` Latin numbers on A and B
   (tokens equal, edge MI, singletons, h2 and reset equal to 1e-9).

If either fails: control-failed, and nothing further is scored.

## Measures and rule

`scripts/gates.py` at the Voynich layout's token count, as in T461. Four gates: edge MI excess within
25% of Voynich, singleton share within 25%, h2 within .15 bit in both encodings, line reset in band.

All 72 settings are scored on A. Chosen setting: most gates passed on A, ties by the smallest
|edge - V|/V + |singletons - V|/V. B is then scored for the chosen setting, and descriptively for any
other setting that passes all four on A.

- Favored: the chosen setting passes all four gates on B and misses at most 4 of 12 T448 traits on B.
  The issue says "some unfitted setting"; to keep B held out only the A-chosen setting can carry it.
  A pass on B by another A-passer is reported but leaves the verdict undecided.
- Refuted: no setting on A has edge MI excess within 25% of Voynich.
- Otherwise undecided. A control failure abstains.

Descriptive: does any setting with m > 0 put singletons within 10% of Voynich on A at equal tokens
while passing the h2 gate? Also the chosen setting over ten further seeds (1 to 10, both layouts).
Anything added after seeing results is labeled exploratory.
