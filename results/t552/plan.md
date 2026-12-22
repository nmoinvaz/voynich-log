# T552 plan: trait bands from the manuscript's own quire-to-quire spread

Issue #168. Written before any model or Latin text is scored against the intervals.
`scripts/t552_quire_jackknife.py` holds the rule; this file fixes it.

## Hypothesis (a scribe's physical process)

A 15th-century scribe copying one text in another week would not repeat his own figures to the glyph.
His hand, ink, and the quire he is filling change what he writes. The 25% bands of T448 are a guess at that
spread. The manuscript itself shows how large it is: each quire is one stretch of his work. If the Voynich's own
quire-to-quire spread is wide, some misses the cipher models share (A's near-repeats first) are not gaps.

## What favors it over the strongest alternative

The strongest alternative is that the gaps are real: the models differ from the book by more than the book
differs from itself. That predicts T535's medians fall outside the jackknife intervals for the three gap traits
below. The hypothesis predicts at least A's near-repeats, and one more gap, fall inside.

## What would refute it

All three gap cells outside their intervals (below). Also, if the intervals are so wide that a doubled
near-repeat rate stays inside, the instrument cannot say anything: control-failed.

## Units

Section = Voynich language A or B (the T448 target, `scorecard.structure`). Quire = the `$Q` code in the ZL3b page
header (`t459_hands.page_info`). Pages are the `zl_lines` pages of the language; a page's quire is its header's.
Quires present: A has 11 (A B C D E F G H O Q S; 11,194 words), B has 9 (D E F G H M N Q T; 22,996 words).
Quires differ much in size (B: M and T hold 77% of the words). The interval is not weighted by size.

## Interval (fixed)

For each of the 12 T448 traits and each section: delete one quire (all its pages), recompute the trait on the
rest with `T4.measures(T, T4.SEED)`, giving n leave-one-out values theta_(-i), n = number of quires.
SE_jack = sqrt((n-1)/n * sum_i (theta_(-i) - mean(theta_(-i)))^2). The interval is theta_full +/- t(.975, n-1) * SE_jack,
with t = 2.228 (A, n 11) and 2.306 (B, n 9). The full-section value is the scorecard value. No other choice
is made after seeing a number. The leave-one-out range is reported, not used.

Extras, same procedure, same rule, decided now: the gate measures of T535's table: singleton share, h2 over
characters and over glyphs (`gates.h2`, chars as `"".join(word)` symbols), edge MI in bits (`gates.edge_excess`), and
split share (`t252_joins.joins`). Only h2 enters the verdict.

Drift. The statistic is the Spearman rho of Jensen-Shannon distance against distance in page order, over pages with
>= 80 words each cut to 80 random words (`scorecard.equal_pages`, seed 5). With a quire removed, each remaining page
keeps its cut from the full-book draw (so the random draw does not change with the deletion), and the remaining pages
are renumbered 0..m-1 in book order: the bound book without the quire. The permutation p is not recomputed; the
interval is on rho. A model text is scored by its median rho against that interval, not by the old
"rho >= .1 and p < .01" rule.

Types per 10k and one-edit neighbors use the first 10,000 words of whatever text remains, as the scorecard does.

## Scoring a model

Per model, section and trait: take the median over the model's seeds of the trait value. A miss under the new
rule counts if the median is outside the interval. The old rule is `SC.match` / `T4.misses` on the same medians
(drift: median rho and median p, old categorical rule). Also listed: the median over seeds of per-seed miss counts
under each rule, as the earlier logs counted. T543 has one seed per text (650). T546 has two readings (half, cell).
No verdict of any logged task changes.

## Controls, run first

0. The jackknife with nothing deleted reproduces `T4.measures` on the full section (all 12 traits identical), and
   `T4.measures` on each model's saved text reproduces the stored value in the task's json (T535: `t448`, `near`;
   to 1e-9) under `PYTHONHASHSEED=0`.
1. Seed noise: the full-section values under 5 other seeds (the stochastic traits only reshuffle) are reported with
   their sd beside SE_jack. Descriptive. A trait whose seed sd exceeds its SE_jack is flagged: its interval is partly noise.
2. Latin halves. `vx.bible("Latin")`, the first 60,000 words (Genesis on), normalized as T448 (`T4.norm`), cut into
   words 0-29,999 and 30,000-59,999. Each half is laid into the A and the B skeleton (`SC.wrap_into`, scale from
   the half's first 20,000 words as in `T4`). The Latin half's pseudo-quire of a page is the Voynich quire of the
   page at the same position. For each layout: the jackknife interval of half 1, from that layout's quires; trait
   agrees when half 2's value is inside it. Pass: >= 11 of 12 agree in both layouts. The reverse direction is listed.
3. Doubled near-repeat rate. Half 2's observed near-repeat share is doubled: excess' = 2 * (1 + excess) - 1.
   Pass: outside half 1's near-repeat interval in both layouts. Same arithmetic on the Voynich's own value
   is listed (does the Voynich's interval exclude its own doubling).
4. Discrimination, descriptive: the plain Latin half-1 text in each layout against the Voynich's intervals
   (should miss the traits the 25% bands reject).

If control 0, 2 or 3 fails: control-failed, the models are not scored against the intervals, and the failure and
the Voynich intervals are reported.

## Gap cells and decision rule (T535, seeds 610-614 medians)

Gap cells, chosen now from T535's old-band misses and the logged gap list (F606, F617): near-repeat excess in A,
types per 10k in B, and h2 in B (chars and glyphs; the cell counts as outside only if both are outside).

- favored: controls pass, T535's A near-repeat median is inside its interval, and at least one of the other two
  gap cells is inside.
- refuted: controls pass and all three gap cells are outside.
- undecided otherwise.

Abstain: if a model text's `T4.measures` fails to reproduce its stored values, that model is not scored.

## Also reported, deciding nothing

Every cell for T533, T535, T539, T543 (Italian, Pliny), T544, T546 (half, cell): old-band and new-interval misses,
and which traits flip. The leave-one-out table per quire.

## Exploratory (labeled as such in the report)

Anything not above: size-weighted jackknife, other drift conventions, per-quire leave-out influence ranking.
