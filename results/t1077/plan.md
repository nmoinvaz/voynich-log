# T1077 · Recount the T716 power gate

[Issue 680](https://github.com/nmoinvaz/voynich-log/issues/680) ·
[Original plan](../t716/plan.md) · [Published table](../t716/report.md)

Both T716 and T710 were run by others. My T763, T793, T794, T807, T809
and T883 inventories include T716. T794 screened its paragraph flags.
I wrote T667 and read the published T716 table before this proposal.
After filing I consulted the delegated reader and calibration conventions.
Use fresh Python standard-library code without reviewed imports.

| Reading | Section | Final | Left out | Used | Target | Hits / 20 |
|---|---|---:|---:|---:|---:|---:|
| ZL3b | A | 137 | 2 | 135 | .232 | 1 |
| ZL3b | B | 420 | 59 | 361 | .133 | 5 |
| IT2a | A | 158 | 6 | 152 | .235 | 3 |
| IT2a | B | 435 | 73 | 362 | .078 | 2 |

Supported on exact counts, target errors at most .0005 and four stops
below 16 hits. Refuted on any miss. Undecided if a check cannot run.
T716 stays undecided. No observed room comparison, deals or secondary arms.

## Checks and gate

Commit toy paragraph allocation, tercile ties, a known planted sign and
a reversed-sign mutation before real counts. Use ZL3b-n.txt and IT2a-n.txt
in the ledger's dl/ivtff, with DATA overriding dl. Record SHA256 for both.

Use T667's split-filtered continuing lines to compute the population
word-length SD and reproduce its pooled final means. Require at least
two physical continuing lines in a paragraph for the simulation. Use
their median physical width as reference. Keep final-line width without
the last word, the mean readable length of the rest and the page pool
of all readable word lengths. No real final-word length enters the
room contrast.

Cut at interpolated thirds, including ties at both boundaries. Use room
before the simulated word and its separating space to set the weight
direction. Draw a new length from that page's token distribution with
exponential tilt. Recompute room including the simulated word and
recompute terciles. Take the top minus bottom mean standardized contrast.

Match half the published five-decimal T667 final mean by bisection over
200 common draws from Random(1716). Start with [0,1], double the high
bound if necessary, then take the upper endpoint after 30 halvings.
Use 20 held-out draws from Random(2716). Include the untilted control
on the same draws. Hold the new terciles fixed within each trial and
bootstrap pages 2,000 times using Random(716). Detect when the lower
percentile is above zero. Verify all CSVs byte for byte.
