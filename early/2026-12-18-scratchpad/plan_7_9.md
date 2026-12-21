**Plan: tests 9 and 7 (rules fixed before any Voynich scoring)**

Prior work checked: Timm (2014) and T174 found words of a line recur in the lines just above; T358/T371 found the word-straight-above echo (O/E 1.51 in B) but could not tell glancing up from copying. T052 refuted B = A plus up to 3 string rules; T082 found herbal A vs herbal B overlap inside the Latin book-pair range. Currier's A/B split as "two languages or two codes" is an old open question; we know of no full glyph-map test.

**Test 9: copying from his own draft (dittography runs)**
- Question: does the line-above echo come as copied runs of words (a copyist repeating part of the exemplar line, or its start), or as single words (glancing up while composing)? Forward eye-skips (omissions) leave no trace without the draft; only the backward kind (dittography) is testable.
- Statistic: K = continuation rate with the line above minus the same with the line two above. Continuation: among lower words found at a non-final place of the upper line, the share whose next word equals the upper match's next word. Triples of consecutive lines in one paragraph; 1,000 page bootstraps.
- Positive control: runs of 2-3 words copied from the line above (half the upper line's start to the lower line's start, half straight above), planted at the rate that reproduces the Voynich's own lag-1 word excess (u1 - u2). Negative control: single words copied from straight above at the same rate. Bases: the Voynich with each page's lines shuffled (same vocabulary, no contact), Latin and German Bible poured into the Voynich's lines; 10 seeds each.
- Control check: on every base, every C seed above every G seed, and mean C - mean G >= 3 x the Voynich's bootstrap SE. Else control-failed.
- Rule: supported if the Voynich's K CI excludes 0 and K >= the midpoint of the G and C means on the shuffled-Voynich base; refuted if the CI's upper bound is below that midpoint; else undecided. ZL and IT2a.
- Script: `scripts/t386_copy_runs.py`

**Test 7: A and B as one language under two keys**
- Question: does some glyph map (permutation or many-to-one) turn herbal A's word list into herbal B's?
- Measure: token-mass overlap (T052), 1,600 tokens per side from random whole pages, 3 draws. Search: steepest-ascent hill climb over single-glyph reassignments and swaps from identity, frequency rank and 2 random starts; glyphs with < 20 tokens fixed; both directions, best kept. g = (best mapped overlap - identity overlap - the search's lift on same-language pairs A/A and B/B) / (same-language ceiling - identity overlap).
- Positive controls: Pliny NH 20-23 vs 24-27 with part 2 re-keyed by a random letter permutation (3 seeds); herbal A half vs half with part 2 re-keyed by a random glyph permutation. Each must recover g >= .8.
- Negative controls: Latin Bible vs Italian Bible and vs German Bible (different passages). Must stay g <= .4.
- Rule: Voynich mean g >= .6 supported, <= .3 refuted, else undecided; ZL and IT2a. Permutation-only result reported alongside.
- Script: `scripts/t386_two_keys.py`
