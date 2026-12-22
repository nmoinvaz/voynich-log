# T535 plan: T531's scribe with edge-keeping revisions

Issue #151. Written and committed before any T535 text was scored. Registered run, no fitting.

This is not a blind design. Every part was chosen after its own runs were seen (F575, F596-F598, F600, F601), on the
same plaintext and target. Only the combination and the seeds are new.

## Hypothesis (the scribe's process)

The cipher scribe has the Latin Bible, six tables and a deck of cards on the desk, as in T531. At each new quire he
copies the tables and alters some entries by one glyph, but he leaves the first and last glyph of every entry as it
was. T531's scribe loses junction coupling only because his revisions change word edges; keeping the edges should
give coupling back at the same settings.

## Can the evidence go both ways?

Yes. T531 also has the card habit and fusion, and either could cost coupling whatever the revisions do. Types per
10k in B missed on every T531 text and need not move.

## Settings, all fixed

T531's: r2, m .25, fixed card order, s 2 in both sections, strict quire revisions r .05, card habit h .4, fusion
f .08, q .70 (B) and .50 (A). Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000
letters used. `PYTHONHASHSEED=0`, `python3 -P -s -B`.

The only change: `t530_edge_revisions.edits` replaces `t498_sheet_mutate.edits`. `t531_combined.py` and
`t530_edge_revisions.py` are imported unchanged.

## Controls, run first

1. With edge-keeping off, the script reproduces `results/t531/B_seed580` (lines and layout) byte for byte.
2. T518's three controls of the slot-regular classifier pass.
3. With edge-keeping on, every quire's tables keep every entry's first and last glyph, and share no spelling between
   letters in a column.
4. The reader recovers at least 99% of the plaintext letters on every verdict text, A and B.

Any failure: control-failed, and nothing is scored against the Voynich.

## Decision rule (issue #151)

Verdict seeds 610-614, A and B. Misses are of the 12 T448 traits against the section's Voynich text, median of five
seeds.

- **favored**: B misses at most 2 and A misses at most 3, reader at 99% or more.
- **refuted**: B misses 5 or more.
- **undecided** otherwise.

## Ablation (descriptive, decides nothing)

B, seeds 610-612, with h, r or f set to 0 in turn, against the full cell on the same seeds: misses, types per 10k,
edge MI excess. Reader accuracy is listed; an ablation text under 99% is flagged and does not change the verdict.

## Also reported, deciding nothing

The 12 traits per seed, `gates.py` measures, drift rho, near-repeat excess, split share, T518's slot-regular token
and type shares, and the misses of T509, T530 and T531 beside T535's.

## Abstaining

Seeds are not replaced or added. A seed with no unambiguous spelling writes no text: control-failed. Anything chosen
after seeing results is labeled exploratory.
