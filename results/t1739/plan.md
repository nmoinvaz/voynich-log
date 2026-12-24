# T1739 plan: recount of T296

Inputs read before this plan: results/t296.md, results/t296.log (empty), finding F298, the T296 task row.

## What is counted

For Voynich B and A, the filler and the planted key: lines, same-indicator pairs, delta and its 95% interval.
Then the two control gates and the call on Voynich B.

## Parse steps, blind first pass

1. dl/ivtff/ZL3b-n.txt. Language from the page header $L. Paragraph loci (type P).
2. Drop <...> comments; [a:b] gives a; {ab} keeps its letters (also report with them deleted);
   @nnn; codes and other non-letters drop. Words split on . and , .
3. A line is used if it has at least 6 words. Indicator: first glyph of the first word,
   with ch, sh, cth, ckh, cph, cfh as single glyphs.
4. D: 1 minus the cosine of the glyph-bigram counts (word edges included) of words 2..n.
   This stands in for the T282 distance, which the row does not define.
5. Separation: difference of positions among all paragraph lines of the page; buckets 1, 2-3, 4+.
6. Delta: buckets holding both kinds, mean same minus mean different, weighted by same-pair count,
   pooled over pages (F298 says the logged estimator was pooled). The per-page form of the rule
   is reported beside it, not deciding.
7. Interval: 2000 bootstrap draws over pages, 2.5 and 97.5 percentiles.
8. Filler: B line layout, seeds 21, 22, 23. The T287 scribe is not defined in what was read; the
   first pass uses a placeholder copy-and-change scribe.
9. Planted: four rewrites e->ee, ch->sh, o->a, final y->dy, one per indicator glyph, applied to each
   of words 2..n of the filler with probability .3.

The reviewed code's conventions replace steps 2 to 9 where they differ, after the first pass is
committed and pushed. Each difference goes in unstated.csv. Numbers are judged under the code's convention.
Controls are computed and printed before the manuscript is scored.

## Tolerances

- Line and pair counts: exact.
- Voynich delta (no random draw): equal to the last printed digit.
- Interval ends, and filler and planted deltas: |recount - target| <= 4*sqrt(2)*SE + 0.0005,
  taking SE_target = SE_own = SE.
  - Interval ends: SE = sd of that end over 40 bootstrap seeds, each with the target's draw count.
  - Filler and planted deltas: SE = sd of delta over 20 independent seed triples.
  - Filler and planted interval ends: SE = sd of that end over the same 20 triples.
- A seed-exact reproduction is noted when it happens but does not change the tolerance.
- Values that depend on set or dict order are reported over hash seeds 0 to 4 and judged by the spread.

## Deciding rows and rule

Deciding: lines, pairs, delta and both interval ends for B, A, filler and planted; the two gates
(filler interval includes 0; planted interval below 0); the call (B interval below 0 = supported).

supported: every deciding row passes and the gates and call follow.
refuted: any deciding row fails, with a concrete case.
undecided: a check cannot run.
Abstain on the manuscript call if a control gate fails.
