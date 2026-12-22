# T849 · Calibrate the T846 control before testing line fill

[Issue 452](https://github.com/nmoinvaz/voynich-log/issues/452) at cfb11657.
Keep the [T846 plan](../t846/plan.md), samples, statistics, thresholds and
verdicts. No observed group results have been calculated. The only design
change is the planted strength. Fix the mean reduction at twice the required
size, independently of T841's pooled result.

## Calibration on sorted values only

Use T846's frozen [panel](../t846/panels.csv) and
[paragraph](../t846/inventory.csv) lists with T841's sorted interiors.
Require exact key coverage. Use NumPy PCG64 with SeedSequence lists
[849, reading index, group index, arm, trial, purpose]. Index readings
and group labels in sorted order, including S and T. Arm 3 is calibration,
arms 0 and 1 negative and planted trials, arm 2 observed. Purposes from
zero are normal innovations, exchange draws and bootstrap draws.

| Calibration quantity | Value |
|---|---:|
| Target mean R | .20 |
| Maximum error | .02 |
| Independent plant draws per cell | 500 |
| Rho grid | .00 to .99 by .01 |

Generate a fixed matrix of independent normal innovations per cell at
trial zero. Reuse it at each grid point. Restart the stationary process in
each paragraph. Assign lengths in rank order as T841. Stop at the first
rho meeting the target, record the grid and both bracketing means, and
stop as untestable if unreachable or outside tolerance. Commit the choices
and send them to the coordinator before the gate.

## Gate and decision

Use T846 toys and fresh gate draws independent of calibration. Require all
four primary groups to pass. Commit the gate before any observed group score.

| Setting | Value |
|---|---:|
| Trials per arm per cell | 100 |
| Shuffles per trial | 999 |
| Minimum plants detected | 80 |
| Maximum negatives detected | 10 |
| Minimum R | .10 |
| Maximum one-sided p | .05 |
| Shuffles per observed group | 9,999 |
| Independent whole-page draws within groups | 2,000 |

Use T846's joint call on clear for persistence. Drawing-confined requires
significance on drawing, a clear upper interval below .10 and a positive
lower bound for drawing minus clear. Use 95% percentile intervals. Both
persistent supports, both confined refutes, otherwise undecided. Report
T and S separately as descriptive. Clear is a markup proxy. No inference
about the cause. Replay all outputs byte for byte.
