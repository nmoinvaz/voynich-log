# T901 plan

Committed before the gate and the score. The rule is the filed one (issue #504), with
Random(f'901:{label}'). No statistic of this rule has been computed on the manuscript's word order:
the pilot shuffled it or planted it before every run.

## Inputs

ZL3b-n.txt and IT2a-n.txt from dl/ivtff/, dl/bible/Latin.xml and results/naibbe/sr_0.004.txt. Each
JSON file records their sha256. Parse, pages, lines, words, touching slots, exchange and the
half-page placebo are T881's, imported from scripts/t881_order.py.

## Statistic

- Glyphs: `ch`, `sh` and the benched gallows count as one. A word's first two and last two glyphs
  are its edges. A word of one or two glyphs is its own edge.
- For a pair of different words touching n >= 2 times in one language, k times with a first:
  q(a->b) = (O2 + 4 r1) / (E2 + 4), r1 = (O1 + .5) / (E1 + .5).
  O2 counts touching slots with a's last two and b's first two glyphs. E2 = row x column / total in
  that table. O1 and E1 are the same for one glyph. Both tables are per language.
- The pair's own touching slots, both orders, come out of O, row, column and total first.
- p = q(a->b) / (q(a->b) + q(b->a)). T = sum[(k - np)^2 - np(1 - p)]. S = T / sum[n(n - 1)/4].
- Both tables are counted again in every copy. The placebo's tables come from its own pairs.
- The p-value reads T, one-sided: (1 + copies with T at or above the real T) / 1000.

## Gate

Per transcription, 40 sets an arm. Each set starts from the manuscript with its words exchanged
within cells. A plant then draws each slot's word from its cell, after the word before it.

| Arm | Weight of a candidate x after a | Passes if p <= .01 in |
|---|---|---|
| shuffled | no plant | at most 2 |
| word 70/30 | 1.4 or .6 by the pair's own direction | at least 32 |
| common-word 75/25 | 1.5 or .5, only if both words are among the 50 commonest | at least 32 |
| edge only | exp(1.3 z) of (a's last two, x's first two), z standard normal | at most 6 |
| edge only, T881's statistic | the same sets | at least 32 |

- The 50 commonest are the transcription's word types with most tokens in the slots used, both
  languages together, ties to the type met first.
- The edge weights are drawn anew for each set and shared by both languages.
- A word after itself, a line's first slot and unreadable cells get no weight.

Before the arms run: T881's parse and exchange checks, the word plant matched draw for draw against
T881's, and the statistic recounted in plain Python on one shuffled copy.

A failed arm makes the call control-failed, and nothing is scored.

## Calls

| Call | Condition |
|---|---|
| supported | adjacent p <= .01 and placebo p > .01, in both |
| explained-by-control | adjacent p <= .01 in both, placebo p <= .01 in either |
| refuted (the edges give the order) | adjacent p > .05 and S minus its copies' mean < .02, in both |
| undecided | anything else |
| control-failed | a gate arm fails |

## Side numbers, no verdict

- T881's statistic on the same copies, and the share of its excess that stays.
- Currier A and B apart.
- Pairs one glyph edit apart against the rest.
- Pairs of two of the 50 commonest words against the rest.
- Latin and the Naibbe ciphertext poured into the page layout, both statistics.

## Reruns

`scripts/t901_run.sh gate|score`, with and without `-I`, byte-identical. The score step also recounts
the manuscript's T and S from the pages in plain Python. One process at nice -n 10.
