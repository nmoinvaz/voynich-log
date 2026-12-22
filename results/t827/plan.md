# T827 plan: does the page-turn echo have a direction?

Issue 430. Frozen before any run. `plan.sha256` holds this file's hash; `score` refuses to run if it changed.

## Question

F296 found next-page foot-to-first echoes at about twice the random-page rate. Topic, hand, language and drift
are symmetric. A carry-over mechanism is not. For each page turn, compare the carry-over pair
(foot of p, first of p+1) with the swapped pair (first of p, foot of p+1), on the same two pages.

## Units and definitions (T294's, unchanged)

- Pages with text, in header order. A transition is a consecutive pair (p, p+1).
- Within-quire transitions decide: pages with the same `$Q`. Quire joins are listed separately, not scored.
- foot(p) = last 3 words of the last paragraph line plus all label words. first(p) = first 3 paragraph words.
  Words are `[a-z]+` after T294's cleanup (first branch of `[a:b]`).
- Match = any pair of words, both 4 or more letters, equal or one edit apart.
- F = 1 if match(foot(p), first(p+1)). R = 1 if match(first(p), foot(p+1)). D = sum F - sum R.

## Test

- Null: sign-flip of each transition's (F, R). Only discordant transitions move D, so each draw is
  2 x Binomial(m, 1/2) - m for m discordant transitions. 10,000 draws.
- p = (1 + #(null D >= D)) / 10,001, one-sided. The exact binomial tail is printed beside it.
- Random streams: `random.Random("827:<label>")` seeds a numpy generator; labels are in the script.
- Readings: ZL3b V0 decides, IT2a replicates, ZL3b V1 (T813, second branch at all 817 groups) is reported beside
  and changes no call.

## Rule

- control-failed: any control below fails.
- untestable: a gate below fails.
- supported: D > 0 with p <= .0125 in ZL3b V0 and p <= .05 in IT2a.
- refuted: ZL3b V0 p > .10 (both gates passed, so the plant would have been found).
- undecided: anything else.

## Gates (1,000 copies each, per reading; the output counts calls only and never prints the real D or R)

1. Plant: in each copy, round(.05 x transitions) randomly chosen eligible transitions get one 4+ letter foot word
   copied over a random one of the first three words of the next page. Eligible: foot has a 4+ letter word and the
   next page has a first word. Called = D > 0 and p <= alpha, with alpha = .0125 for ZL3b and .05 for IT2a.
   Pass at 800 or more calls of 1,000.
2. Scramble: in each copy every transition (p, p+1) pairs p with a random page q of the section and hand of p+1
   (q not p or p+1): F = match(foot(p), first(q)), R = match(first(p), foot(q)). Calls at .0125 must be 30
   or fewer of 1,000, in both readings. Calls at .05 are printed for information.
3. Reversal: with the page list reversed, F and R trade places and D flips sign exactly, in both readings.
   Printed as pass or fail only.

## Controls (run and committed before any manuscript D)

Page cutting follows T207: 40-word paragraphs, 5 per page, foot = last 3 words of the page, first = first 3 words.
Same matching rule and test.

1. Timm generator, stored text `voynich_phase6/data/timm_generated_text.txt` (T207's, 53 transitions).
   Pass = D > 0 and p <= .05. If D > 0 but p > .05 the literal rule passes and the strict one fails; both are
   reported and the control counts as failed unless the coordinator says otherwise.
2. Latin Bible (T207's pages; transitions inside one book). Pass = not called (D <= 0 or p > .05).
3. Added, not in the filed rule: the 20 Timm texts of T795 cut the same way (about 2,400 transitions),
   pooled. It reports whether the generator's D is detectable at a size the stored text lacks. It cannot
   rescue a failed control 1; it explains one.
4. Offset: the same test inside pages, last 3 words of line l against first 3 of line l+2 and first 3 of l
   against last 3 of l+2, for paragraph lines in one paragraph and each with 3 or more words. Reported beside, no call.
5. Page order: T808's Table 14 and Table 15 leaf orders for leaves 75 to 84 replace the current order; D and p are
   reported beside, no call. Transitions across a changed quire boundary count as joins.

## Reader check

Before gates, the forward-only counts (F, never R) over all 225 transitions and the 17 quire joins must equal T294's
5 exact, 25 one-edit, 0 of 17 at quire ends.

## Outputs

`results/t827/`: `gates.csv`, `controls.csv`, `scores.csv`, `verdicts.csv`, `manifest.csv`, README with tables and a graph.
