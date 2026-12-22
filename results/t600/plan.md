## T600: practice changes the hand (plan, fixed before any block is scored)

Issue #216. Measure only, Voynich. No text is generated. Controls run first; if one fails, nothing is scored.

### Hypothesis (the scribe's process)

Hand 1 sat down with all six tables open. Early on he looked entries up and copied them; over the book he learned them by
heart and picked up the pen habits (lifts inside an entry, stopping a word at two half-units, running on to three) that
hands 2 and 3 show from the start. If so, the link between a word's last glyph and the next word's first glyph (edge
excess) rises through hand 1's pages toward B's level (+.25), while the fluent hands 2 and 3 stay flat.

### Strongest alternative

Content, not practice. Hand 1's pages run herbal, astronomical, biological, pharmaceutical in binding order. Edge excess
may differ by section or quire (the vocabulary drifts through the herbal pages), so a trend in hand 1 could be a change of
subject, with no change in the man. The flat hands 2 and 3 help only a little: they cover other sections. A rising hand 1
therefore favors learning only over "no trend", not over "section drift". This test cannot separate the two. It can only
refute learning (no trend) or leave it open.

### Can the evidence go both ways?

Refuting: yes, a flat hand 1 refutes it. Favoring over the alternative: no, see above. The result can at most be
"favored" in the rule's sense, which means a trend of the predicted size and shape exists. Section drift stays open.

### Page order caveat

Binding order is not production order. The archive's page-order work (`~/v/vr/docs/ORDRE_DES_PAGES.md`, S90, S149-151)
found misbound bifolios and uncertain order, and in quire 13 f78v and f81r belong to one sheet. A 15th-century scribe
wrote on loose bifolios that were gathered later. A drift in the writing would follow the order of writing, which binding
order may not match. A true trend is blurred by misordering; a trend can also be a product of the binding. Hence the
second ordering by quire only (below).

### Data and measurement

- Pages: `t459_hands.page_info()` on ZL3b (`$H` hand, `$Q` quire, `$L` language). Running text: `t130_133.zl_lines`
  (`P` loci, labels excluded). Hands 1, 2 and 3 only; every page of the hand is used whatever its language
  (hand 3 has two A-language pages, 747 words).
- Order: quire letter A to T (ZL letters follow binding order), then folio number, then recto before verso, then the
  subpage digit. Alternative order: quire only, pages inside a quire in random order (200 draws, Random(6002)).
- Blocks: the hand's words in that page order, cut into contiguous blocks of exactly 1,000 words; a line is cut where the
  block ends; the tail under 1,000 words is dropped.
- Per block: `gates.edge_excess(lines)` (within-line pairs, 20 shuffles, seed 0). Run-on proxy: the share of the block's words
  longer (in glyphs) than the 90th percentile of word length in that hand. It stands in for words of 3+ half-units; it is
  a proxy, not T581's measure.
- Statistic: Spearman rho of block index against edge excess, per hand. One-sided p (rho >= observed) from 2,000
  permutations of block order, `random.Random(600)`, p = (1 + hits) / 2,001.

### Controls (run first, output kept whether or not they pass)

1. 200 page-shuffles of hand 1 (Random(6001)), cut into blocks, rho against block index. Registered criterion: |rho| < .3
   in at least 90% of the shuffles.
2. A planted trend: hand 1 in its binding order with a share of its text replaced in place by hand 2's, the share rising
   linearly from 0 in the first block to 50% in the last (Random(6000), 200 draws). The swap unit is a whole line: a hand-1
   line is replaced, with the block's share as probability, by a randomly chosen hand-2 line of the same word count. A
   single-word swap would break the glyph pairs that carry the coupling and cannot raise it; it is run beside as a
   check and decides nothing. Registered criterion: the median rho over the 200 draws is at least .6.

Known before running (data-free arithmetic, not a look at the manuscript): with 10 blocks, random order gives Spearman rho
an SD of about .33. Exact value, from 200,000 random permutations: P(|rho| < .3) = .61, P(rho >= .6) = .036, and the
95th percentile of rho is .55. Control 1 as registered (90% below |.3|) cannot be met by any text with 10 blocks, however
well behaved, so it is expected to fail by design. It is run as registered and the failure reported. A calibrated version
(the same shuffles judged against the permutation 95% bound |rho| < .65 two-sided, i.e. a false-positive rate at or under
5%) is reported beside as exploratory.

### Decision rule

Favored if hand 1's rho >= .6 with p < .05 and hands 2 and 3 each have |rho| < .3. Refuted if hand 1's |rho| < .2.
Undecided otherwise. Control-failed if either registered control fails; then hands are not scored. Reported beside, deciding
nothing: the quire-order result, the run-on proxy per block with its rho, section and quire of each block.

### Reported but not deciding, only if scoring is reached

An SVG of edge excess per block against block index, one series per hand, with the A level (+.137) and B levels
(+.261, +.246) from T176 marked.
