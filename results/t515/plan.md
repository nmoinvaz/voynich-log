# T515: can the fused cipher reach Currier A's split share at all?

Written before any run (issue #131).

## Hypothesis

The scribe enciphers Latin with his tables, a deck reshaped by exponent s, a chart for the next card, and now and then writes two words
as one (rate f). Some s and f give Currier A's split share (33.2%) on A's layout while the text still deciphers.

Split share: of the words written once, the share that split into two words each written five or more times (T252).

## Scan

- s: 0 to 2 in steps of .125. f: 0 to .24 in steps of .03. 153 cells.
- r2, m .25, fixed card order, T504's reader. Plaintext: Latin Bible, the first 56,000 letters of `vx.bible` (the first 60,000 words,
  Genesis on).
- A at q .50, seeds 520 and 521.
- B at q .70, same grid and seeds. A description only; it decides nothing.
- Per cell and seed: split share, singletons, h2 (characters and glyphs), edge MI excess, reader accuracy.

## Controls, before any scoring

1. Three saved texts reproduced byte for byte (T504 A seed 470, T511 A seed 490, T509 B seed 480).
2. The split measure gives Voynich A 33.2% and B 41.2%, and can score a cipher text above the line (T509 B seed 480, about 35%).
3. The reader reads T511 A seed 490 at 99% or more.
4. The bookkeeping that marks run-together tokens leaves the text byte-identical.

If any fails, the scan is not run: control-failed.

## Decision rule

A cell is readable when the reader recovers at least 99% on both seeds. A cell's split share is the mean of its two seeds.

- **Refuted for A** if no readable cell has an A split share of at least 75% of Voynich A's (24.9%).
- Otherwise list the readable cells that do, with singletons (within 10% and 25%), h2 (within .15 bit in both encodings) and edge excess
  (within 25%).

The maximum over 153 cells is a search, so a cell that reaches the line is a candidate that fresh seeds must confirm, not a result. A
refutation covers only this grid, deck order, chart and q. If the maximum sits on the grid's edge, say so. If no cell is readable,
abstain (untestable).

## Exploratory

Of the one-off words, the share made by running two words together, against one-off words that are a single word from the tables, and how
often each kind splits.

## Saved texts

Only the two seeds of the best A cell (highest split share among readable cells; ties to the smaller f, then the smaller s), each with
its `.layout.json`.
