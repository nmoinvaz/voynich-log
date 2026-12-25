# T473 plan amendment 1

Written after the smoke run (`smoke.log`, one full-budget job of each kind, 128 x 1,000,000) and before any gate or Voynich row. `plan.md` and its hash are unchanged.

What the smoke run showed: the Part 1 gate job read Naibbe at .918. The Part 2 shared-unit job read it at .146 overall and .249 on shared-unit tokens, with the two-value solve and the standard solve equal on those tokens. In a 500,000 x 8 check the standard solve on the shared text returned a degenerate reading (score -2.889 against -2.815 on the unshared text, accuracy .175 against .904), so the blind choice of units starts from a bad baseline. The Part 2 gate as planned is likely to fail.

Change: no bar, rule or verdict changes. One diagnostic arm is added to control (ii), `shared-oracle`: the shared text solved in the two-value mode with the 4 shared units and their second letters given from the truth, 3 seeds, no baseline solve. It has no bar. It separates a failure of the blind choice from a failure of the mode itself, and is reported next to arms (a) to (c).

Compute, from the smoke run at load 6 of 8 cores: a Naibbe job takes about 20 minutes, a Part 1 language job (real and shuffled) about 20 minutes, a Part 2 language job about 32 minutes.
