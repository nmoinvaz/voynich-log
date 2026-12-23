# T1296 plan: independent recount of T590

Issue #899. Written and committed before any count.

Read before this plan: the issue, results/t590/plan.md, reading.md, TEXTS.md, F662, the head of one
stored text and its layout, the head of ZL3b, and plan.md files of earlier tasks that define the
measures (T450, T456, T461, T478, T502, T515, T562 among them). A search over plan.md files also
printed single matching lines of other plans, one of them line 34 of results/t588/plan.md (the same
wording as T590's). No script and no other T590 or T588 output was opened.

## What is counted

1. The two halves of ZL3b paragraph pages by T590's leaf rule: pages, leaves and words per quire.
2. Voynich half 1, half 2 and whole section, per section: word types, singleton share, split share,
   edge excess, R, end lock (MF) and word-length CV.
3. The same on the ten stored results/t590/*_seed95*.lines.jsonl texts, cut by layout page index to
   half 1, half 2 and whole layout.
4. Band calls on half 2 for edge and R per seed; medians of types, singletons and split share over
   the five seeds of each section.

## Steps (natural readings)

* Loader: IVTFF page headers give $Q and $L. Paragraph loci are loci whose type starts with P, in
  file order. Inline comments and <...> tags are dropped, [a:b] takes a, braces are removed. Words
  split on . and , . A word with any character outside a-z is dropped. Page order is file order.
* Glyphs: cth, ckh, cph, cfh, ch and sh are one glyph; every other letter is one.
* Types: distinct words in the text measured, not scaled.
* Singleton share: types seen once / types.
* Split share (T252): of the types seen once, the share that cut at a glyph boundary into two types
  each seen 5 or more times in the same text.
* Edge excess: MI in bits of (last glyph, first glyph of the next word in the line), minus the mean
  MI over shuffles of the second members across all pairs.
* R: edge excess / the same excess for adjacent glyph pairs inside words.
* MF: mean over words of 2+ glyphs of P(word-final | the word's last glyph).
* CV: population sd / mean of word length in glyphs.
* Draws: 2,000 shuffles, random.Random(1296).

The plans do not define the reset, word MI, near-repeat, one-edit, halves, drift, types-scaling and
R-last traits well enough to rebuild them. They, the 12-trait miss counts and the halves comparison
are computed in a second pass, after the first pass is committed, under the reviewed code's
convention, and listed in unstated.csv.

## Tolerances, fixed now

* Counts (words, pages, types, traits that differ, seeds in band, misses): exact.
* Values with no random draw (shares, MF, CV, h2): round to the printed figure.
* Draw-based values: |T590 - mine| <= 3 x sd x sqrt(1/20 + 1/N) + half a unit of the last printed
  place, sd being the sd of my N draws of that value (20 is the draw count earlier plans state).
  Medians and ranges over seeds use the largest seed tolerance.
* Band: |x - t| <= max(.25 |t|, floor), floor .02 for edge and R.

## Deciding rows

Every number in F662 and T590's report that the issue puts in scope decides: half words and pages,
traits differing between halves, half-2 edge, R, types, singletons and split share for the Voynich
and for both chosen cells, seeds in band, median misses, and the verdict that follows from T590's
rule. Not deciding: anything from the fit grid (out of scope), the T581 byte control and reader
recovery (they need T581's code), and exploratory full-layout values.

## Decision rule (from the issue)

supported if every deciding value matches under the reviewed code's convention; refuted if one
fails, with a concrete case; undecided if a check cannot run.
