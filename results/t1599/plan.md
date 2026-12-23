# T1599 plan: blind recount of T058

Frozen before any count. Issue #1202. Machine surface-laptop-4, Python 3.10.0, standard library,
one process, below-normal priority. Solver commit 73d38a1c (built, not used).

## Sources read so far

- Issue #1202, results/t058.md, results/t056.md, the T058, T056 and T1599 rows, F050 and F051.
- One grep also printed the T045 and T1548 rows and F049, F885, F887, F1639 and F1647.
  They are outside the rule's source list. They show the edge MI definition, "within-page
  shuffles x5", "pseudo-pages of 300" and that T1548 reproduced the values.
- Data: the head of each Bible XML and a count of its `<seg` lines.
- Exposure: in earlier sessions I read t045_separators.py, which T058 imports, and the t063, t054,
  t184_192, t193_200, T413e, T864, T681, T283 and T117 code. This session has none of that text.
- Not opened: t058_edge_verses.py, t056_edge_lines.py, t045_separators.py, vx.py, results/t1548/.

## Blind reading (frozen)

1. Files dl/bible/{Latin,Italian,Vietnamese,German,Finnish}.xml, not the -tok variants.
2. Verses are `<seg type="verse">` in file order. Text is lowercased. Words are maximal runs of
   letters. No Unicode normalization. Verses with no word are skipped. The first 6,000 are kept.
3. Edge pair: (last letter of the left word, first letter of the right word), one code point each.
4. Within pairs: adjacent words inside a verse. Across pairs: last word of verse i and first word
   of verse i+1, for all 5,999 ends.
5. MI is the plug-in estimate in bits. Excess = observed MI minus its expectation when the second
   letters are permuted among that set's own pairs (own-start shuffle), computed exactly.
6. Within pairs are cut to the across count by sampling without replacement. Own within excess is
   the mean over R = 200 samples.
7. Kept share = across excess / own within excess.

## Tolerances (fixed)

- Verse-end counts: exact.
- Every other value is draw-based. It matches if
  |target - own| <= 4 * sqrt(SE_t^2 + SE_o^2) + half the last printed digit
  (0.0005 bits for an excess, 0.5 point for a share).
- SE_t: SD over R = 200 replicates of the target's procedure (one within sample and K shuffle
  draws). K is the count the reviewed code ran; the blind pass uses K = 5.
- SE_o: 0 for the across excess (exact); SD / sqrt(200) for the within excess; for a share, by the
  delta method from the within SE_o.
- If the reviewed procedure differs from the blind reading, the reviewed one is judged, both are
  reported, and SE_t follows the reviewed procedure. The formula does not change.

## Deciding rows (26)

- Per language: verse-end count, within excess, across excess, kept share (20 rows).
- Per language gate: share below 30% on the same side as T058, or own share within the share
  tolerance of 30% (5 rows).
- Call: T058's "refuted" follows if at least 3 of the 5 languages keep 30% or more (1 row).

supported: all 26 pass. refuted: one fails, with the case. undecided: a check cannot run.

The Voynich's -9% to 6% is T056's (recounted in T1522). It is quoted, not recomputed.
Hash seeds 0 to 4 are run if the reviewed procedure depends on set or dict order.
