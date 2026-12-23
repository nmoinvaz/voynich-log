# T743: which null-side seven-pair calls survive the binomial gate?

12 of the 18 logged null-side units are weak under T739's binomial plant, and 6 keep 80% power. The weak ones are in F788, F800, F821, F825 and F840. F800's drift call would also not have run: only 1 of hand 1's quires passes the binomial gate, and T712's rule needs 4.

This is a methods audit. No new observed statistic was computed and findings.csv is unchanged.

## Rule

A unit stands if its logged count is on the excess side, or if at least 160 of 200 binomial plants of ratio 1.37 are detected. Otherwise it is weak. The units, design and rule are in [plan.md](plan.md), committed before any binomial run.

| Units | Number | Stand | Weak |
|---|---|---|---|
| Logged excess | 65 | 65 | 0 |
| Logged null | 18 | 6 | 12 |
| Count withheld (untestable or control-failed) | 21 | 0 | 21 |

![Binomial detection per unit](t743.svg)

## Findings to qualify

| Finding | Weak null units | Binomial | Proposed caveat |
|---|---|---|---|
| F788 | ZL3b cross-break (p .16) | 53.5% | ZL's miss is under a gate with little better than even power, not the 20 of 20 logged; it is not evidence against crossing |
| F800 | quire F in ZL3b and IT2a; quire A in IT2a | 46.5%, 35.5%, 79.5% | F's 1.07 is not evidence that F lacks the tie. Under the binomial gate only quire C is testable in either reading, so the drift rule (4 quires) could not have run |
| F821 | label under line, both readings | 21%, 22.5% | "no tie" was never gated; the 1.37 plant completes in only a third of trials |

F825 is also weak (64%, 62%) but already carries this caveat. F840's four units are weak, and its verdict already says untestable. Neither needs a change.

F811 (last word before the stem) and F814 (line n's opener, own opener) keep their null-side calls. F814's IT2a line n unit sits exactly on the line, at 160 of 200.

## What limits the reading

- F800's quire point applies T712's 4-quire rule to the binomial units. That step was not in the fixed rule. The plant-free predicted rates give 2 testable quires per reading, still under 4.
- A plant that cannot reach its goal counts as a miss, as in T739. The plant swaps inside a stratum (a page, for these units) until no swap raises the total. Where many trials stop short, the flag reflects the plant's reach more than E:

| Unit | Plants completed | Binomial | Plant-free predicted |
|---|---|---|---|
| F821 label under line, ZL3b | 66 of 200 | 21% | 92% |
| F821 label under line, IT2a | 67 of 200 | 22.5% | 89% |
| F840 line n's opener, ZL3b | 17 of 200 | 0% | 83% |

- 200 trials give a standard error of about 3 points near 80%. F800 1|A in IT2a (159) and F814 line n in IT2a (160) are within that of the line.
- Excess units stand by the rule even where power is low. That says nothing about their size estimates.
- The issue names T710 (F802) and T723 (F812). Neither verdict uses a seven-pair total, so they have no unit here.
- T705, T721, T724, T726, T730 and T737 use the page or stratum exchange with T739's plant (`t708_glance.plant`).

## Checks

- Fixtures pass. A mutation that lets the plant move down makes them fail.
- T736's hand 2 gives 111 (ZL3b) and 104 (IT2a) detections, as logged. All 18 T732 and T736 units then equal results/t739/regate.json.
- Every rebuilt unit matches its logged pair count and E.
- All runs exit 0.

## Files

| File | Content |
|---|---|
| plan.md, units.md, units.json | units, verdicts, fixed-gate calls and design, committed first |
| run_t*.json, task_t*.log | binomial detections per task |
| regate.log | comparison with T739 |
| exits.txt | exit code of every run |
| calls.json | one record per unit with its call |
| t743.svg | detection against E |

Scripts: `scripts/t743_units.py`, `t743_gate.py`, `t743_run.sh`, `t743_report.py`.
