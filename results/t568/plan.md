# T568 plan: which glyph pairs carry the cipher's excess h2

Issue #184. Written before any T568 number was computed. Descriptive; the rule gives no verdict.

## Question (the scribe's process)

T564 found that no single habit of T535's cipher scribe (card habit, run-together words, revisions) sets B's excess
h2: each removes about 0.07 bit. T535 B sits near 2.226 bits against the Voynich's 1.996. A scribe copying a table
spelling writes one glyph after another; the hypothesis is that the extra uncertainty sits in a few glyphs whose
successors the tables spell more evenly than the Voynich does. That would point at the table spellings. If the gap is
spread over most glyphs in proportion to how often they occur, it would point at something that acts on the whole
stream, such as how often one glyph follows another everywhere.

## Inputs (nothing generated, nothing downloaded)

- T535 B verdict texts `results/t535/B_seed610..614.lines.jsonl`. Words are glyph tokens; characters are the letters of
  each token joined (`gates.h2` over characters, as `t535.json` `gates.h2c`).
- Voynich B as `mx.setup` + `SC.structure("B")` (`U.V["B"]`), the loader every T5xx script uses; characters via
  `N.chars(N.flat(...))`.

## Measure

Stream = `gates.stream`: characters of each word then a space, line ends marked by the same space. Pairs are adjacent
stream symbols. h2 = H(pairs) - H(first members) = sum over c of p(c) * H(next | c), p(c) the share of c among first
members. The part of c is p(c) * H(next | c). Symbols: every character that occurs, space included.

Gap of c = (median over the five T535 texts of its part) - (Voynich part). Total gap = median T535 h2 - Voynich h2
(median of sums; the sum of per-symbol medians is reported beside it). Top ten = the ten symbols with the largest
positive gap. For each: p(c), H(next|c), top three next symbols with probability, in T535 (median over texts) and
Voynich. Share = sum of the ten gaps / total gap.

## Controls, run first, output kept even if failed

1. On all texts (five T535, Voynich B, the shuffled ones) the parts sum to `gates.h2` within 1e-9.
2. The recomputed h2 of each T535 text equals `gates.h2c` stored in `results/t535/t535.json`, and the Voynich's equals
   the value in `results/t564/t564.json`, within 1e-9. Failure = the loader differs from the earlier work: control-failed,
   Voynich not scored.
3. Shuffled within word (random.Random(568) on each word's letters, one pass): T535 B seed 610 and Voynich B. Letter
   counts, word lengths and p(c) must match the unshuffled text exactly. Reported beside the real parts: the part left
   after shuffling, and the real minus shuffled part, per symbol. What survives shuffling is word-boundary and word-length
   structure; what is lost is word-internal order. As a stability check, 20 further shuffles (seeds 1000-1019) give the
   mean and range of total h2 for each text.

## Reading aids fixed in advance (no verdict attached)

Beside the share, report what it would be if the gap were spread (a) evenly over the symbols (10 / number of
symbols) and (b) in proportion to the Voynich part (the ten symbols' share of the Voynich h2). Report the ten symbols'
share of T535's own h2 as well. The number of symbols with a positive gap and the summed negative gap are given, since
a share over 100% means the other symbols run the other way.

## Decision rule

Descriptive. No verdict is issued, so the report states "descriptive, no verdict". The report states which of the
reading aids the share exceeds and by how much, and nothing more. A decomposition by the current glyph cannot separate
table spellings from the scribe's habits; it only locates the gap. Any split of a gap into a frequency part
(p(c) differs) and a spread part (H(next|c) differs) is exploratory and labeled so.

## Not in scope

No fitting, no new T535 texts, no other plaintexts, no per-quire cut.
