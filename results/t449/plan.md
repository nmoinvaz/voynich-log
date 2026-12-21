# T449 plan: formula-book Latin written by copying (fixed before any scoring)

## Hypothesis
A scribe composing a herbal or recipe book writes formulas. He writes some words by copying a word he wrote a
moment ago with one sign changed. Heavy-abbreviated medical Latin plus this copying habit reproduces the traits
abbreviation alone leaves untouched (near-repeats, one-edit neighbors, vocabulary size), and so fits the Voynich
better than Timm's generator, the strongest alternative (T448 misses: A 7, B 4 of 12).

## Texts
- Pliny, Natural History books 20-27 (plants and remedies), same cleaning as T448 (notes removed, u/v, i/j merged),
  sliced by book offset from `dl/pliny`. Primary text.
- Apicius books 1-5 (`dl/apicius`, tags removed, bare Roman numerals dropped). About 7.5k words, so layouts A and B
  are only partly filled and B is not a disjoint text. Second text, replication only.
- Whole Pliny (T448's text) is used for the positive control only.

## Mechanism
1. Abbreviate each word with T448's `abbreviate` (heavy; "plain" = letters as signs).
2. Walk the stream. Each word, with probability p (seeded RNG separate from the scorer's), is replaced by a
   one-sign variant of a word drawn uniformly from the last k emitted words (copies included). Nothing is copied
   at the start of the stream. Variant = substitute, insert or delete one sign (type uniform among the valid
   ones; new sign drawn from the stream's own sign frequencies; never equal to the source; length stays >= 1).
3. Pour into layouts A and B exactly as T448 (`wrap_into`, same scale, same 30000-word offset for B when the stream
   has more than 75000 words; Apicius whole in both). Score the same 12 traits against the same bands.
Copying runs across line and paragraph ends; the scribe does not know the layout. A line-aware copier is an open lead.

## Grid (fixed)
p in {0.20, 0.35, 0.50} x k in {2, 5, 10}. Each point is run with 5 copy seeds (449-453). A trait counts as matched at
a point when it matches in >= 3 of 5 seeds. Misses = 12 minus matched traits.

## Selection (layout A only)
Best point = fewest A misses (heavy Pliny books 20-27). Ties: smaller p, then smaller k. Layout B is scored for the
chosen points only; the only other B cells before the verdict are p=0 baselines, which do not enter the rule. Anything computed on B afterwards is exploratory.
Plain Pliny gets its own best-A point by the same rule. Apicius gets its own, same rule.

## Comparators (read from `results/t448/t448.json`, recomputed with the same match function)
- T448 heavy Pliny (whole text): A 8 misses, B 8. Timm: A 7, B 4.

## Controls (run first, output kept even if failed; if one fails, report it and score no Voynich layout)
- C1 copy with p=0 returns the stream unchanged.
- C2 positive: whole-Pliny heavy at p=0 through this script's pipeline reproduces T448's heavy Pliny values in A and
  B (all traits equal to 1e-9; drift rho within 0.002, because T448's scorer depends on set order).
- C3 the reference miss counts recompute as 8 (A), 8 (B) for heavy Pliny and 7, 4 for Timm.
- C4 mechanism: heavy Pliny 20-27 at p=.5, k=2 has higher near-repeat excess and one-edit share than at p=0, on A.

## Decision rule (Pliny books 20-27 decides; Apicius is reported beside it)
- Favored: on B, the chosen point misses fewer traits than Timm (< 4, so <= 3) AND fewer than T448 heavy Pliny
  (< 8), controls pass. Misses count = 12 - traits matched in >= 3 of 5 seeds.
- Refuted: no grid point moves >= 2 traits on A relative to T448 heavy Pliny, where moved = traits that T448 heavy
  Pliny (A) misses and the point matches (the net moved-minus-broken is reported too).
- Otherwise undecided. If Pliny is favored and Apicius is not (or the reverse), the verdict says so.

## Copying alone
Plain Pliny 20-27 gets the same grid on A. Copying alone does as well if its B misses (own best-A point, and at the
heavy point) are <= heavy's B misses at the heavy point. If so, abbreviation adds nothing to the copying story.

## What can go wrong (stated up front)
- Line reset (Voynich 0.00) is a property of the page, not the stream; copying across lines may worsen it.
- One text, one abbreviation scheme of my own, a single copy rule. A miss here does not rule out other copy rules.
- Apicius is small; its B layout overlaps A.
