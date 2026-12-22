## T614: practice changes the hand, with a control that can pass (plan, fixed before any block is scored)

Issue #230. Measure only, Voynich. Redo of T600 (F683) with a rule a text can meet. Controls run first and their output is kept
whether or not they pass. If one fails, the hands are not scored.

### Hypothesis (the scribe's process)

Hand 1 sat down with the tables open. Early on he looked entries up one by one. Over the book he learned them and picked up
the pen habits that hands 2 and 3 show from the start. If so, the link between a word's last glyph and the next word's first
glyph (edge excess, `gates.edge_excess`) rises through hand 1's pages in binding order toward B's level (+.25), while the
fluent hands 2 and 3 stay flat.

### Strongest alternative

Content, not practice. Hand 1's pages run herbal, astronomical, biological, pharmaceutical in binding order, and edge excess
may differ by section or quire. Binding order is also not writing order (S90, S149-151: misbound bifolios, f78v/f81r one
sheet). A rising hand 1 favors "a trend of the predicted size and shape exists", not learning over section drift. Only a flat
hand 1 can refute learning. The per-block section and quire are reported beside so the reader can see the confound; they decide
nothing.

### Can the evidence go both ways?

Refuting: yes. Favoring over section drift: no (same limit as T600). The result is scored by the rule below only.

### Data and measurement (T600's loader, unchanged)

- `t600_practice_hand.load`: ZL3b `$H` hand, `$Q` quire, running-text lines (`zl_lines`, `P` loci, labels excluded), Davis hands 1,
  2, 3, pages in quire, folio, side, subpage order.
- Blocks: the hand's words in that page order cut into contiguous blocks of exactly 500 words (a line is cut where the block
  ends, the tail under 500 is dropped). Hand 1: 20 blocks, hand 2: 21, hand 3: 23.
- Per block: `gates.edge_excess` (within-line pairs, 20 shuffles, seed 0). The script uses a faster re-implementation, same
  arithmetic and same random stream, checked against `gates.edge_excess` on every real block (agreement to 1e-12).
- Statistic: Spearman rho of block index against edge excess. One-sided p = (1 + #{permuted rho >= observed}) / (1 + N), from
  N = 2,000 page-order permutations (pages shuffled within the hand, blocks recut and rescored after each shuffle),
  `random.Random(614)`.

### Controls (run first)

1. Null rate. 200 random page orders of hand 1 (`Random(614001)`), each scored with the same procedure. The 2,000 permuted
   rhos come from one `Random(614)` pool, shared by the 200 orders (the null depends only on the page set, so one pool is the same
   test run with one permutation stream). Passes if p < .05 in 2-8% of the 200 (4 to 16).
2. Power. T600's planted trend: hand 1 in binding order, each line replaced with chance rising linearly 0 to 50% over the 20
   blocks by a hand-2 line of the same (nearest) word count, `Random(6000+i)` for plant i. Each plant has its own page-order
   null, so each is scored from N = 300 permutations (`Random(614100+i)`), not 2,000, to fit the compute budget (200 plants x 300
   = 60,000 recut-and-score passes). p resolution is 1/301. A smaller N makes p less sharp, not anti-conservative. Passes if
   p < .05 in at least 80% of 200 plants (160).

### Decision rule (scored only if both controls pass)

- Favored: hand 1 p < .05 and rho >= .4, hands 2 and 3 each p > .10.
- Refuted: hand 1 p > .25.
- Undecided: anything else.
- Control-failed: either control misses its bar; the hands are not scored.

### Reported but not deciding

Edge excess per block per hand; section and quire span of each block; hand 1's observed rho against the shared pool;
one SVG (edge excess per block against block index, one series per hand, A +.138 and B +.25 marked) only if scored.
Anything chosen after seeing results is labeled exploratory.
