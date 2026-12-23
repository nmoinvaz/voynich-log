# T1332 plan: independent recount of T708 (issue #935)

Written before any count. Nothing is committed or pushed from this sprite; `plan.sha256` pins this file's hash and time before the first run.

## Question

Do T708's ZL3b and IT2a values (F796 and `results/t708/t708.md`) follow from its stated rule, recomputed by a runner who did not write T708 or T702?

- Favors the claim: every deciding value matches within its tolerance and the call (mixed) follows from T708's rule applied to the recounted numbers.
- Refutes it: one deciding value fails under the reviewed code's convention, with a concrete case (file:line in `checks.csv`).
- Undecided: a check cannot run.
- The data can deliver either outcome: all inputs (ZL3b-n, IT2a-n) are present, and the counts are deterministic.

## What was read before this plan

`tasks.csv` rows T708 and T1332, F796, `results/t708/t708.md` (the report), `results/t358_ZL3b-n.md` and `results/t358_IT2a-n.md` (T358's definition of the vertical pair), `results/t658/plan.md`, `README.md` (T658's classes and opener expectations) and `results/t1307/{plan.md,README.md,unstated.csv}` (an earlier recount of T358, read for T358's conventions). Not opened: any T708, T702 script, log, json, plan or notes. T708's and T702's scripts are read only after `first_pass.csv` is written.

## Data and parse (first-pass reading)

Files `dl/ivtff/ZL3b-n.txt`, `IT2a-n.txt`. Pages with `$L=A` or `B` only (pooled; A and B also apart). Loci whose type starts with `P`. A paragraph runs from `<%>` to `<$>` and never crosses a page.

1. Remove `<!...>` comments, `<%>`, `<$>`. `[a:b]` takes `a`. Braces dropped, content kept. Apostrophes dropped. `@nnn;` is one sign. Words split on `.` and `,`. Empty words dropped.
2. Gaps: a line containing `<->` is a gap line. `<~>` is removed and joins its neighbors into one word.
3. A word with any character outside a-z (after step 1) is unreadable. It is removed from the word list but keeps its width.
4. Width and place are in glyphs: `ch sh cth ckh cph cfh` each count one, then one per space. Line length is the sum of widths plus spaces.
5. Class of a word: `cth cph ckh cfh` map to t, p, k, f. `ch` is ch, `sh` is sh. Else the first letter if it is q, o, d, y, s, t, k, p, f. All else is `other`. Twelve classes.
6. Vertical pair (d = 0): two consecutive lines of one paragraph, both without a gap, each with a kept word. For each non-first kept word of the lower line, the word above is the last upper word starting at or before its start offset (the upper line's last word when the offset is past the end). Pair = (upper class, lower class).
7. Opener table: adjacent lines in a paragraph, first kept word's class. Slots: first, second and last line fixed, the rest exchangeable, as T658 plan. Expected count of a pair is the sum over adjacent line pairs of P(upper) x P(lower): indicator for fixed slots, c/m for one middle slot, c_A(c_B - [A = B])/(m(m-1)) for two middle slots. Calibrate the line rules (unreadable first word, gap lines) against T658's printed ZL list (control C1).
8. Mid-line null: lower classes of the pairs permuted within cells of (page, fifth of the lower word's start in its line, parity of the lower line's locus number); upper classes fixed. E(A,B) = sum over cells of U_A L_B / n_cell, exact. Draws are used only for p values and standard deviations (seed 1332).
9. Eligible pair: exact expected count >= 5 on ZL3b in the respective table. Both readings use the ZL list.
10. MI: plug-in over the 12 x 12 observed table, nats.
11. Spearman rho: average ranks of O/E (zero observed ranks lowest) over pairs of different class eligible in both tables (84 on ZL). Page bootstrap, 2000 draws, seed 1332, per-page observed and expected vectors summed under the resampled page weights. Interval = 2.5th and 97.5th percentiles, sorted[round(q (B-1))].
12. Seven pairs: y>o y>d o>q d>q s>q q>ch q>sh. Total observed, exact E, O/E, one-sided upper p = (1 + #(draw >= obs))/(1 + N) with N = 10000 permutations per reading. A and B totals come from the same draws.
13. Call: general glance if the rho interval lies above .3 and total p < .05. Opener habit if the interval includes 0 and total p > .2. Else mixed.

## Unstated steps

Where this plan's reading differs from the code's, the code's convention is read after `first_pass.csv`. Each difference goes to the unstated-steps table in README with its effect. Tolerances below do not change.

## Tolerances (fixed now)

- Exact counts (observed cell counts, n, pages, strata, eligible-pair counts, totals) must match exactly.
- Deterministic printed values (exact expectations in the opener table, MI, same-glyph opener expectations) match within half a unit of the last printed digit.
- Draw-based printed values: |own - target| <= 4 sqrt(SE_t^2 + SE_o^2) + half a unit of the last printed digit.
  - Own null means are exact, so SE_o = 0 for them. SE_o for p is sqrt(p(1-p)/10000). SE_o for bootstrap bounds is the standard deviation of the bound over 8 independent 2000-draw bootstraps.
  - Target draws are not reported. The smallest count consistent with the six printed p values read as (k+1)/(N+1) or k/N is 1908, so N_t = 1908 for null means and p. The bootstrap is stated as 2000 draws.
  - SE_t of a null mean E_c = sd_c / sqrt(1908), sd_c from my 10000 draws. SE_t of O/E = (O/E)(SE_t(E)/E). SE_t of log O/E = SE_t(E)/E.
  - SE_t of p = SE_o(p) sqrt(10000/1908).
  - SE_t of rho = sd of rho over 400 copies of my mid-line expectations perturbed by N(0, SE_t(E_c)). SE_t of a bootstrap bound = sqrt(SE_o^2 + SE_t(rho)^2).
- Units of the last printed digit: expectations 0.1, O/E 0.01, log O/E 0.01, p 0.0001, rho and bounds 0.001, MI 0.0001.

## Deciding rows

Decide the verdict: every exact count and deterministic value in the tables of both readings (n, pages, strata, eligible counts, MI, observed counts for the seven pairs, the opener and mid-line observed cells, the same-glyph table, the opener expectations); and the draw-based headline rows (seven-pair E, O/E and p for A+B, A, B; same-glyph mid-line E; rho and both bounds for the four rows of each reading), plus the call.

Reported in `checks.csv` but not deciding: per-pair mid-line E and log O/E cells (about 100 per reading).

Not rebuilt: T708's controls (a) to (c) and the Seeds 1 to 20 trial tables. Their pass counts are T708's own rule checks on synthetic texts, and the task row lists no recount of them.

## Controls (run first, kept whatever the result)

- C1: my opener expectations reproduce T658's printed ZL list (89 pairs, 6 decimals) and its observed q>ch 63, ch>q 23.
- C2: my vertical pairing reproduces T358's n at d = 0: ZL 19984 (A 5142, B 14842), IT2a 19328 (A 4665, B 14663).
- C3: fixtures. A hand-made 6-line paragraph gives known opener expectations, a 2 x 2 table gives a known MI, a 5-point set gives a known Spearman rho. The null mean E matches the mean over 10000 permutations within 4 SE.

If C1 or C2 fails, report it, vary the unstated step named in the report (labeled exploratory) and do not score T708 until a variant passes. A variant chosen after seeing a miss is exploratory and is listed as such.

## Run

`nice -n 10 python3 -I -B scripts/t1332_recount.py ...`, one process per reading, at most two processes. Two runs into separate folders, `cmp` on every output.
