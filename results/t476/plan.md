# T476 plan: the key-like pages as a table order

Written before any scoring. Data: `~/w92/dl/ivtff/ZL3b-n.txt` only.

## What the archive says about these pages

The S100 report folder (`research/2026-12-14-quart-de-tour`) is not in the read-only checkout. Only the
index line is available:

* S100 (f57v wheel, "a needle on the wheel"): the needle position fits 0/17 positions at the flower
  point and 17/17 at a pivot adjusted on the four quarters. Hiding each quarter in turn, the corrected
  rule recovers 26 of 68 positions. It is a statement about where on the wheel a needle points, not
  about how text is ordered.
* Phase 41 (f57v ring): the ring is 4 repeats of 17 entries. `f` and `p` sit in the same place across
  repeats (Stolfi's observation, found in five EVA readings). In ZL `r` sits at positions 4 and 12 of every
  repeat, so the 17 entries are not 17 distinct letters (16 classes after merging the variants). No key or
  value is validated; the list is not turned into an alphabet.
* Phase 42 (f49v margin): counting rules (line, word and code counts, running or per paragraph) fail in
  ZL and IT; the gcd of count differences between repeats of a sign is 1 in all 13,088 configurations. It
  removes "the margin signs are counters"; it says nothing about their order.
* S15/S16 (f66r): paired signs of the margin column do not predict five held-out finals; one margin mark
  can face different initials, which invalidates a fixed table (initial of line -> mark).
* Nothing in the archive tests the glyph sequence of these four lists as a stepping order over word
  first glyphs.

## Hypothesis

A scribe working with a table or disc steps through it in the order the key-like lists show. If he
advanced a pointer by a small, preferred amount from one word to the next, the offset between consecutive
words' first glyphs, measured along the listed order, would be peaked (low entropy).

## Fixed readout (before any statistic)

**Order objects.** An order is the list of distinct entries of a key-like sequence, in first-occurrence
order, read in ZL3b with the first reading of `[a:b]` alternatives, `,` read as `.`, `{x}` as `x`.
Entries that are not a single EVA glyph token (`@NNN;` codes, the word `air`, the capital `I`) stay in the
order as placeholders. They take a place on the ring but match no word. Reading direction (clockwise or
not, top-down or bottom-up) does not change the entropy: reversing negates every offset. The start point
of a ring does not either (offsets are differences). So no direction choice is needed.

| Order | Locus | Entries (first occurrence) | L |
|---|---|---|---:|
| f57v ring | f57v.3, first cycle of 17 | o l d r v x k m f @169;v t @170; @171; y I @172; (second `r` at position 12 dropped) | 16 |
| f49v column | `*L0` single entries, f49v.1-51 | f o r y e @140; k s p @192; @164; d | 12 |
| f66r column | f66r.16-49 (single entries; lines 1-15 are words, left out) | y o s sh d f @169; x air t @172; c @195; l r p ... in first-occurrence order of those lines | from file |
| f76r column | `*L0` single entries, f76r | s d q o l k r | 7 |

The exact lists are written by the script into `orders.json` before scoring.

**Word to step.** The first glyph of a word is the first token of `cth|ckh|cph|cfh|ch|sh|[a-z]` (the repo's
glyph tokenizer in `song_check.TOK`). A word whose first glyph is an order entry sits at that entry's rank.
Words whose first glyph is not in the order (e.g. `q`, `ch`, `s`, `a` for the f57v ring) are not on the
disc and are dropped, with the pair.

**Pairs.** Consecutive words inside one line of running text (paragraph loci `P*`), both on the order. No
pairs across line breaks (the junction stops there, STRUCTURE item 4). Labels, ring text and key lines are
not text. `[a:b]` takes the first reading; `,` is a space.

**Offset.** `(rank(next) - rank(prev)) mod L`. Statistic: plug-in entropy H of the offset histogram, bits.

**Evaluation set.** All Currier A pages (`$L=A`) and all B pages, separately. The page that carries the key
is left out of its own evaluation (f49v for A; f66r, f76r for B; f57v has no paragraph text).

**Null.** 1,000 random permutations of the order's entries (placeholders included), same pairs, same L.
`p = (1 + #{H_perm <= H_key}) / 1001`. Minimum attainable p is .000999, so p < .001 needs the key order to
beat all 1,000. Seeds fixed in the script.

## Decision rule (the coordinator's)

An order passes in a language if p < .001. The hypothesis is *favored* if at least one of the four orders
passes in both A and B **and** the alternative check below passes for that order and language.
*Refuted under this readout* if no order passes in either language. *Undecided* if an order passes
but the alternative check does not, or passes in one language only. *Control-failed* if the controls
fail; then the Voynich is not scored.

Eight tests (4 orders x 2 languages) are run, so p < .001 per test is not a family-wise bar. Any pass
is also re-run with 10,000 permutations; a pass with fewer than ten null draws at or below it in 10,000
is kept, otherwise noted.

## Strongest alternative

The first-glyph marginal is very uneven and some orders will happen to put the common glyphs at
frequent differences. Then H is low under that order even with no chaining between words. Check
(`alt`): shuffle the words of each page among its paragraph lines (line lengths kept), 200 times. For
each shuffle, z = (H_key - mean H_perm) / sd H_perm over 200 random orders. The real text's z must be
lower than all 200 shuffled z values (p < .005). If it is not, the order's gap is a marginal effect and
the order is not favored.

Other alternatives left to a later task: a scribe chaining by the previous word's last glyph (the
junction) with the first glyph following from it; an order that is only frequency rank.

## Controls (run first, kept whatever the outcome)

1. **Positive.** For each order and language: generate first-glyph streams on the real line structure
   (real pair counts, real first-glyph marginal over entries), in which, with probability q, the next entry
   is the current entry plus 1 or 2 places on a **random** order pi* (50/50), else a draw from the
   marginal. The test with pi* as the key order must give p < .001 for q = .8. Reported also for q = .2
   and .4 as a power curve. 20 replicates each; pass = at least 19 of 20 at q = .8 (and the planted order
   found among the 1,000: its p is the rank among them).
2. **Negative (wrong order).** The same planted text scored with the real key order: p reported; expected
   not significant.
3. **Negative (no chaining).** i.i.d. first glyphs from the real marginal, 100 replicates per order and
   language: the share with p < .05 should be near .05 (accept .01-.11).

If control 1 fails, the verdict is control-failed and the Voynich is not scored.

## Exploratory (labelled in output, not used for the verdict)

* Key page included in its own evaluation.
* f57v ring with `f` and `p` merged (Phase 41's same-place observation).
* Linear offset (rank difference, no wrap) instead of cyclic.
* Pairs across line breaks.
* Combined A+B.
* Where each key order sits against two named orders: descending first-glyph frequency, and alphabetical.
