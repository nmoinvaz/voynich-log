# T1750 plan: recount of T340 (F369)

Written and committed before any count. Read before writing it: the issue, results/t340.md,
results/nulls/n1c.md, results/nulls/RULES.md (which n1c.md names for its rules), finding F369
and task rows T331, T337 and T340. No t340 code or other t340 output was opened.

## What is counted

- ZL layouts A and B (Currier language from the page header).
- Glyph-level verbose Latin, seeds 1 and 2, per layout: types with at least 10 mid-line tokens,
  N1c flag count, flagged types.
- Plain Latin in the layout: fresh offsets (A 20000, B 40000) and N1b offsets (A 0, B 60000).
- N1c positives: 4-type null list at 5%, seeds 21, 22, 23; planted types flagged out of 12.
- N1c on the Voynich itself: flags per layout.
- T331 s9: its generator is not specified in the permitted reports, so the blind pass does not
  rebuild it. After the blind pass it is rebuilt with the reviewed generator and labeled as not
  independent.

## Parse steps (blind pass)

1. dl/ivtff/ZL3b-n.txt. Keep loci whose type starts with P. <%> or a new page starts a paragraph,
   <$> ends it. <-> and <~> split words; other <...> are removed. Braces are removed and their
   letters kept. [a:b] takes a. @nnn; codes become a glyph of their own. A word with ? is dropped.
   Words split at . and ,. Glyphs: cth, ckh, cph, cfh, ch, sh, else one letter.
2. Latin: dl/pliny XML, books 20 to 27, notes dropped, lowercased, words [a-z]+. From the offset,
   each layout line of n words takes the next n words.
3. Cipher: 100 pair merges on the layout's words (most frequent adjacent pair by token count, ties
   by the pair's order). Units ranked by count; Latin letters of the poured words ranked by count;
   letter i takes unit i after shuffling ranks within bands of 3 with random.Random(seed). A word is
   the concatenation of its letters' units, as a tuple of glyphs.
4. Screen: mid-line token 1 <= k <= n-2. Paragraphs split by index parity into two folds; a token is
   scored from the other fold's tables. Left P(x|F), P(x) from pairs with a mid-line second word;
   right P(y|L), P(y) from pairs with a mid-line first word; all-pairs P(y|x) over P(y) of all pairs
   for the bridge. +0.5 per cell over the glyph alphabet of the scored text.
5. Flag: at least 10 mid-line tokens, Lambda_a >= 10, Lambda_L, Lambda_B, Lambda_R each > 0.
6. Planting: null list = random.Random(4242).sample of the sorted layout types with 5-15 tokens and
   4-6 glyphs; m = round(.05 N / .95) nulls in distinct in-line gaps, types uniform,
   random.Random(seed).

Steps the reports leave open are settled afterwards under the reviewed code's convention and
listed in unstated.csv. The blind numbers are kept.

## Tolerances

- Exact: line and token counts, and, under the reviewed convention and seeds, type counts.
- Draw-based (flag counts, planted scores; also type counts and flagged types in the blind pass):
  within 4 SE of the difference plus half the last printed digit. One draw is run per value in each
  run. For a count h out of n types (or planted types), SE_target^2 + SE_own^2 = 2 pbar(1-pbar)/n
  with pbar = (h_target + h_own + 1)/(2n + 2) when either share is 0 or 1, else
  p_t(1-p_t)/n + p_o(1-p_o)/n. The tolerance on the count is n * 4 * that SE + 0.5.
  A printed range (1-3) is matched if each recomputed value lies within the range widened by the
  tolerance of its nearer end.
- Flagged type names: exact under the reviewed convention and seed.

## Deciding values and rule

Deciding: the four table rows (types, flags, flagged names); plain Latin 1-3; positives A 10/12 and
B 12/12; T331 s9 flags; Voynich flags; gate A (every verbose seed <= 1) and B; the calls
B "no post-hoc null word types above the detection limit" (positives >= 11 of 12, T331 s9 <= 1,
verbose negative passes, Voynich <= 1) and A "control-failed (power)" (positives < 11).

Supported if every deciding value matches and the gate outcomes and calls follow. Refuted if one
fails, with the concrete case. Undecided if a check cannot run.
