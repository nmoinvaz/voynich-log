# T597 amendment: the true-start control, decided after seeing its result

Decision (coordinator, posted on #213): run the main run, labeled exploratory. `plan.md` is unchanged.

What happened. The plan's true-start control required final accuracy >= .95 on T580 B seed 900. It read .901 and the task stopped (commit 241f0b4).

Why the bar was wrong. The loop is type-level: one split per word type, at most one cut, roles W/P/S. Its true start therefore reads .913 at round 0, before any re-split (split match .977), against T587's .990 with token-level units. .913 is the ceiling of this start, so .95 could not be met by any loop at this start. The bar was the coordinator's error.

Amended control, applied after seeing the result (post hoc): the true-start loop must stop by its rule within 8 rounds and move accuracy from round 0 by at most .02 in absolute value. Measured: .913 to .901, drift -.012, stopped by rule at round 3. It passes. The Naibbe control (>= .85) is unchanged and passed at .974.

Consequences. The main run (T580 B seed 900, mdl start, seeds 0, 1, 2) runs exactly as `plan.md` states. The verdict uses the registered rule (>= .60 favored, <= .25 refuted) and is marked "exploratory (control amended after seeing it)". Each seed's accuracy is also given as a share of the .913 ceiling.
