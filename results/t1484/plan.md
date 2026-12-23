# T1484 plan: independent recount of T559

Written before any count. Data: `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt` only. Python standard library only.

## Read before the blind pass

results/t559/results.md and plan.md, results/t542/ plan.md, controls.md and results.md, the T527, T542 and
T559 rows of tasks.csv, findings F609, F623 and F638, the issue, and the first lines and `<f69r>`/`<f70v2>`
loci of the data file. Clock times are in the data (`<!hh:mm>` on the loci), so no script docstring was read.

## Parse and counts

1. A locus is a line `<page.n,XT>` with position mark X and type T. Ring candidates are types starting L or R.
2. A ring is a maximal run of consecutive loci of one type on one page, 4 or more loci, every one with a clock.
3. Angle = ((hh mod 12) + mm/60) * 30 degrees.
4. Label text: drop `<...>` tags; `[a:b...]` keeps the first choice; `@nnn;` is one glyph; drop spaces, `.`,
   `,` and apostrophes. A label holding `?` or nothing is unreadable: it keeps its place, is not scored.
5. Glyphs: cth, ckh, cph, cfh, ch, sh count one each; every other character one.
6. Brace loader, both computed: `keep` keeps the letters inside `{...}` (primary), `drop` deletes them.
7. Gaps: between neighbors in sorted angle, including the wrap. Tied = within 1 degree of the largest. Gaps
   are ordered by the angle where they begin (going clockwise). first / last = first / last tied gap;
   default = tied gap whose middle is nearest 301.5 degrees (10:03).
8. Position = midrank of (angle - gap middle) mod 360 over all labels of the ring. Locus position = index.
9. Ring rho = Pearson of midranks over the readable labels (both re-ranked on that subset); 0 if either side
   is constant. Statistic = mean weighted by readable labels, over the rings of the set.
10. Angle order equals locus order: position equals locus index + 1 for every label.
11. Angle vs locus: the same weighted Spearman of position with index, over all labels.
12. p: 200,000 within-ring permutations of the lengths, share with |rho*| >= |rho| - 1e-12, as
    (hits+1)/(draws+1). Null sd is the sd of rho*. Own seed 1484.
13. Controls, rebuilt: 400 synthetic ZL-format files per plant (none, by first-tie angle, by locus order),
    real labels permuted within ring, read back through the same parser, 2,000 draws per test, p < .01.
    Plant: trim floor(c) + Bernoulli(frac c) glyphs from the end, c = 1 - r/(n-1), r = 0-based midrank of
    the position; at least 1 glyph kept; unreadable labels untouched. A test stops once it cannot reach
    p < .01. Six rows: angle and locus test on each of the three plants.

## Tolerances

- Counts, widths and correlations without draws: recount rounded to the printed digits equals the printed value.
- A range (F638 "4-10", "+.15 to +.17"): both ends match under the same rule.
- Draw-based p and control share: within 4*sqrt(SE_target^2 + SE_own^2) plus half the last printed digit.
  SE = sqrt(p(1-p)/n); n = 200,000 draws (p) or 400 files (share); SE_target = own SE scaled by
  sqrt(own n / target n). Where either value is 0, 1 or the floor, both SEs come from the pooled value
  sqrt(pbar(1-pbar)/n), pbar = (hits_target + hits_own + 1)/(n_target + n_own + 2). Target n is as
  printed, replaced by the count the code runs once read.
- Null sd: same rule with SE = sd/sqrt(2n).
- Control gates R1 >= .90 and R2 <= .02: a share on the other side of its bar but within the tolerance of
  the logged share is judged by the tolerance rule, not as exact.
- No value of mine depends on set order. If the reviewed code's does, run hash seeds 0 to 4 and judge the spread.

## Deciding rows

Every number in results/t559/results.md and in F638: structure counts, C0, the six control shares and their
pass, the registered row, the 32 per-ring rhos, and all descriptive and sensitivity rows. The T527 p quoted in
T559's plan is reported, not deciding.

## Decision rule (issue #1087)

supported if every deciding value matches and the control outcomes and the call (T559's table: favored if
rho > 0 and p < .01, refuted if p > .2, else undecided; control-failed if R1 or R2 fails) follow; refuted if
one fails under that reading, with a concrete case; undecided if a check cannot run. Unstated steps follow the
reviewed code's convention, read after the blind counts are committed and listed in unstated.csv.
