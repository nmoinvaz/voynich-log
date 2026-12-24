# T1734 plan: independent recount of T820 (F922)

Issue #1340. Written and pushed before any count. No decoding. Python standard library only in the t1734 scripts.

## Question

Do T820's values follow from its stated rule: at the rate where the seven-pair O/E reaches 1.41 (10 to 20% of later
openings) MI z is above 5 in 5 of 5 seeds for every generator and section?

## Sources read before this plan

results/t820/ (reports, plan, data), results/t803/ (reports, plan), the T820 and T803 rows, results/t666 and t683
plans. Reviewed code that is not a t820 or t803 script, read for unstated conventions: t325, t327, t549, t649, t658
(means), t666, t683 and t643 helpers. No t820 or t803 script has been opened.

## Data gap

T820's planted texts and T683's texts are not committed, only their sha256 (results/t820/text_hashes.txt,
results/t683/hashes.json). Only T666 w 0 and w 2 (= T820's g1 and g2 at rate 0) are committed, on
agent/t666-opener-glance. So the texts are regenerated: T666's and T683's generators are imported unedited (they need
numpy; they are the reviewed generators, their output is read as data), under my own planting wrapper written from
results/t820/plan.md and README.md. Seeds and eligible share come from results/t820/jobs1.txt and jobs2.txt.

## Method

* Grid: g1 (T666 w 0), g2 (T666 w 2), g3 (T683 before w 2 v 2); A and B; seeds 980-984; rates 0, 2, 5, 10, 15, 20, 30%.
* Plant: after the generator's own open, on a later line whose line above opens with y, o, d, s or q: from
  Random(plant seed), one random() then one choice of the lower glyph, both drawn on every eligible line; plant if
  random() < min(1, rate / e). The lower glyph replaces the first glyph.
* Seven pairs: observed adjacent openings in a paragraph, over T658's exact mean (first, second and last lines fixed,
  middle lines exchangeable), in fractions.
* MI z: my own replay of T549's opening screen: first glyphs of adjacent lines, second line permuted within paragraph
  and last-line flag, self pairs repaired, 200 shuffles, seed 20 (A) or 1020 (B), with the empty pairings drawn too.
* Tie rate R*: smallest grid rate whose median over 5 seeds of the pooled seven-pair O/E is at least 1.41.

## Controls, run first

1. Exact mean equals brute-force enumeration on made-up paragraphs.
2. Regenerated rate-0 g1 and g2 texts equal T666's committed files (newlines normalized); g3 rate-0 sha256 equal
   results/t683/hashes.json.
3. My scorer on the committed g1 and g2 texts equals T666's run records (seven pairs) and T820's rate-0 MI z.
A failed control, or a text the generator cannot finish, makes the affected rows undecided.

## Tolerances (issue #1340's rule)

* Exact: line counts, eligible and planted counts, seven-pair observed and expected, q above ch, to the last printed
  digit, when my text has the logged sha256.
* Draw-based values (when texts differ, and every MI z): match within 4*sqrt(SE_t^2 + SE_own^2) + half the last
  printed digit. One MI z: SE = sqrt((1 + z^2/2)/200). Median over 5 seeds (MI z, O/E): SE = 1.2533*sd/sqrt(5), sd over
  that run's 5 seeds (the target's from t820.csv).
* Seeds of 5 above the bar: SE = sqrt(p(1-p)/5); at 0 or 5 of 5 use pbar = (hits_t + hits_own + 1)/12 for both.
* R*: a different grid rate fails only if the median O/E at a rate between the two differs beyond its tolerance.
* The hashes are a check beside; a hash mismatch alone fails nothing. If blind hashes differ, a second pass with the
  reviewed wrapper's convention is reported beside the blind one.

## Deciding rows

| Row | Value | Target |
|---|---|---|
| D1 | R* per generator and section (6) | g1 15, 20; g2 10, 15; g3 10, 15 (A, B); all within 10 to 20 |
| D2 | seeds with MI z above 5 at R* (6) | 5 of 5 each |
| D3 | median MI z at R* (6) | 10.0, 19.5; 7.2, 16.4; 7.4, 18.6 |
| D4 | median MI z at rate 0 (6) | within -0.2 to 4.0, each against T820's table |
| D5 | Voynich MI z, ZL3b, my scorer (2) | 15.3 A, 11.6 B |

D5 is scored only after D1 to D4 are saved. Its loader is the reviewed one; if only the loader of the logging date
reproduces it, it is judged under that loader and the committed one is reported beside.

The call follows the T820 plan: favored if, at R*, MI z is above 5 in at least 4 of 5 seeds in all six cells.

## Verdict

supported if D1 to D5 match and the call follows; refuted if one fails, with the case; undecided if a check cannot run.
Everything else (the other rates, q above ch, the 2% and 5% cells, T803's classes) is reported and decides nothing.
