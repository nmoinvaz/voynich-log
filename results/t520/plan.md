# T520: hand habits at line level inside Currier B

Written before any hand-labeled scoring. Before writing it I looked only at label-blind spread: page
sd of raw rates over the 32 herbal B pages (o .0220, a .0290, a/(o+a) .083) and of context-adjusted
residuals (below). Hand, quire and page labels were not used in those looks (`results/t520/spread.log`).

## Hypothesis

Hands 2, 3 and 5 write the same Currier language, but each 15th-century scribe had small habits at
the pen: how often his hand wrote `o` or `a`, how many strokes he gave a run of `e`, and which glyph
he closed a line with. Page-level units are too coarse to see this.

## Data

Herbal (H), language B, hands 2, 3, 5 from ZL3b `$H $I $L $Q`: 32 pages, 377 paragraph lines.
Hand 2: 20 pages (D4 E8 F4 G4). Hand 3: 6 (Q6). Hand 5: 6 (F4 H2). Same set as T496/F585.

## Why line level can help, and its limit

T496 found the page spread of raw o (sd .022) and a (.029) swamps a 5% o-to-a habit (shifts o and a
by .006). Raw page spread is not binomial noise only: the binomial floor for o is .015, so true page
variation (topic, quire, hand) is ~.016. Counting lines as independent would buy nothing and is not
done. The only legitimate gain is a better estimate per page: model each glyph's expected rate from
its line and word context, then score each page by observed minus expected. A page is one unit and
pages stay whole in every null. Context-adjusted sd (label-blind, leave-page-out baseline planned):
o ~.017, a ~.006, e ~.016 (in-sample table, optimistic; the real run uses leave-page-out).

## Page values (fixed now)

Baseline = pooled counts over the 32 pages of the dataset being scored, with the scored page left
out. Lines come from `zl_lines` (paragraph-start and paragraph-end flags kept).

- **o, a**: for every glyph position, expected P(glyph = `o`) and P(glyph = `a`) in the cell
  (paragraph-first-line flag, word position in line first/middle/last, previous glyph, next glyph,
  glyph position in word first/middle/last; word edges as `^` `$`). Page value = mean of
  (observed - expected) over glyph positions.
- **e-run**: for every maximal run of `e` glyphs in a word, expected run length in the cell
  (glyph before the run, glyph after it). Page value = mean (length - expected).
- **line-final glyph**: for every line, the last glyph of its last word. Expected P(final = c) in the
  cell (glyph before it in that word, paragraph-end-line flag), for each c in the classes with at
  least 3% of lines pooled (decided label-blind from pooled lines). Page value for c = mean
  (observed - expected) over its lines.

## Tests (page is the unit; 3 families)

Statistic = sum over the family's page values of the squared Welch t of hand 2 pages against hand 3
and 5 pages. oa = t_o^2 + t_a^2; erun = t^2; final = sum over classes of t^2. Two-sided.

Null: whole pages relabeled at random, 12 minority and 20 majority, 100,000 draws (seed fixed),
p = (1 + #null >= obs) / (N + 1). Lines go with their page, so line-level counts only improve each
page's estimate.

Confounding of hand and quire: hand 3 is entirely quire Q; hand 5 sits in F and H; hand 2 in D, E, F, G.
The page null does not separate them. Handled three ways, none of which removes it:
1. Quire yardstick below: how big is a one-quire split inside a single hand?
2. Exact block null: relabel (quire, hand) blocks (2D 4, 2E 8, 2F 4, 2G 4, 5F 4, 5H 2, 3Q 6) with 12
   pages in the minority; report its exact p and smallest reachable p. Descriptive, not part of the rule.
3. Within quire F, hand 5 (4 pages) against hand 2 (4 pages): 70 relabelings, smallest p .014.
   Exploratory and descriptive.
A hand effect and a quire effect of Q/F/H cannot be told apart by this data; "favored" below means
"larger than any one-quire split of hand 2", not "proved to be hands".

## Quire yardstick (fixed now)

For q in D, E, F, G: hand-2 pages of q against the other hand-2 pages, same statistics, z against
20,000 page relabelings inside hand 2 (same sizes). Primary z is standardized against its own null.

## Controls, run first, output kept

Positive: the same 32 real pages. Draw 12 pages at random as "y" (seed per draw) and turn each `o`
glyph in them into `a` with probability f. 20 draws for each f = 0, .01, .02, .05, .10, .20. Page
values are recomputed from the planted text. Null: 20,000 relabelings per draw. The same draws are
scored with the raw page-level frequency statistic (T496 estimator) to show what the context
adjustment adds. Planting is done on random pages, so any real hand or quire signal is spread
evenly (the T496 design). Draws share the same pages and are not independent.
- **Pass** (the rule's control): oa p < .01 in at least 16 of 20 at f = .05.
- **Negative**: f = 0, oa p < .01 in at most 1 of 20 and p < .05 in at most 2 of 20.
- Secondary planted controls, one per other family, same design and same pass bar at .05 strength:
  erun: each `e` run lengthened by one `e` with probability f; final: each line-final `r` in the
  y pages becomes `m` with probability f. A family without a passed secondary control cannot count
  toward "favored", and its p is only reported.
- If the oa control fails, say so and do not score the Voynich.

## Decision rule (fixed now)

- **Favored**: control passed and some controlled family has p < .005 and its z beats the largest
  yardstick z in that family.
- **Refuted**: control passed and every controlled family has p > .2.
- **Undecided**: anything else, including p < .005 that a quire yardstick matches.
- **Control-failed**: report, do not score.
Three families give a family-wise level near .015 for "favored"; stated, not corrected.

## Exploratory (labeled, after the primary)

Hand 2 vs 3 and 2 vs 5 separately; hand 5 vs 2 in quire F; direction and size of page-value means by
hand; the planted control repeated on the real minority pages (this one is contaminated by any real
hand signal, so it is a sanity check only).

## Mechanism

A scribe's physical habit: how his pen shapes `o` against `a`, how many loops he gives an `e` run,
which stroke he ends a line with. Planted o-to-a stands for that habit at 5% of his `o`.

## Amendment after the control (no hand-labeled scoring was run)

The v1 control (`control_v1.log`) failed: oa detected 4 of 20 at f = .05 (rule needs 16). Before any
Voynich scoring, two more estimators were tried on planted data only (`control_v2.log`): the `a`
residual alone (`aonly`) and the `a` share among `o`/`a` slots given context (`slot`). Both also
failed at f = .05 (5 and 7 of 20). The final-glyph planting was widened to any line-final glyph
turned into `m` (v1 planted only `r` to `m`, too few lines). Exploratory power search: `power.log`.
Rule applied: control failed, so the Voynich was not scored.
