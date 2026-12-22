# T489: cipher words run together now and then

Issue #105. Written before any scoring.

## The scribe
He has the Latin text, the Naibbe tables, the chart and his card deck, as in T466 (A) and T484 (B). Writing quickly, he now and then leaves out the space before the next cipher word. The table for that word still comes from the chart or the deck as before. The reader has the same tables and knows Latin, so he splits the run-together word.

Hypothesis: this habit supplies the one-off word types the cipher lacks (F252).

## Design
- Base settings, unchanged: chart r2, m .25, fresh card at line starts; q .50 (A, seed 461) and q .70 (B).
- Fusion rate f: before writing a cipher word that would follow another on the same line, with probability f he joins it to that word. Own random stream, so f = 0 is the base text exactly. Joins can chain.
- A joined word counts as one token. Each paragraph holds the Voynich paragraph's token count after joining, so more plaintext is used as f grows.
- A joined word is not split across lines. Line width scales by the expected word length, 1 / (1 - f), so lines keep about the Voynich's tokens per line.
- Grid: f = 0, .03, .06, .09, .12, .18.

## Reader's split rule
Noisy channel over each line, exact dynamic programming. A written token is cut into one or more pieces, each a word of the tables (or a word with a unique final-glyph restoration, T466). The reading chosen maximizes:
- Latin letter trigram probability, trained on Bible words 20,000 to 60,000, which the enciphered text does not reach; times
- the chance of each piece: 17/36 (one letter) or 19/36 (two letters), times the card share of each table used, times m for a restored glyph; times
- f for each cut and (1 - f) for each token end. At f = 0 nothing is cut.

A secondary reader without Latin (fewest restorations, then fewest pieces, then most cuts after a closing glyph `[ao]?i*[nrlmsg]` or `y`) is reported only.

## Controls, run first
1. f = 0 text is byte-identical to T466's A text and T484's B seed texts, with equal gate measures.
2. The reader recovers >= 99% of the plaintext letters (j=i, v=u; per token, matching blocks against the token's true letters) on A and B at every f. A rate that fails in either layout is dropped before scoring. If every f > 0 fails: control-failed, and nothing is scored against the Voynich. The verdict seeds must also pass.

## Measures
At the Voynich's token count: edge MI excess, singletons, h2 (characters and glyphs), line reset (`gates.py`), the T448 12 traits, T252's split share of one-off words (`t252_joins.joins`), word-length CV and near-repeat excess.

## Choosing f (on A, seed 461)
Among the rates that pass the control and keep both h2 within .15 of Voynich A, the f with the smallest sum of relative distances of singletons and split share to Voynich A. If none keeps h2, the same over all passing rates. B is held out.

## Fixed decision rule
B verdict: medians over seeds 1 to 5 at the chosen f.
- Refuted if no passing f brings A singletons within 10% (relative) of Voynich A.
- Favored if B singletons are within 10% of Voynich B, B split share within 25% of Voynich B's, both B h2 within .15, and the median T448 miss count is not above f = 0's over the same seeds.
- Otherwise undecided.

## Abstaining
If a control fails, no score is reported for that rate. Anything chosen after seeing results is labeled exploratory. Note that the B base setting already sits .154 above Voynich B on character h2 (T484), just outside the band.
