# T838 · Could each small-count test have reached its favoring bar?

[Plan](plan.md) · [Items](items.csv) · [Screen](screen.csv) · [Controls](controls.csv) · [Checks](checks.csv) · [Draw sweep](sweep.csv) · script `scripts/t838_floors.py`

Records audit. Nothing was rerun and no verdict was edited. Floors come from stored files and arithmetic. The only
computation is the brute-force order count in control C3 (5,040 orders, seconds).

## Verdict: refuted

Two findings other than F709 have a favoring side their data could not reach: F840 and F818. Both are already logged
as untestable or blocked, so the log does not hide them. The hypothesis says no finding is unreachable, and these two are.

## Controls (run first)

| Control | Result |
|---|---|
| C1 F709, IT2a floor against bar .01 | 101/2,001 = .0505, above the bar (`results/t633/README.md:10`) |
| C2 F718, stored exact p against bar .01 | 8.7e-13, under the bar (`findings.csv:719`) |
| C3 brute force over 5,040 orders of 7 | 42 tied orders on every histogram; the plan said 14 |

C3 corrected the plan, not the result. The offsets stay the same under any shift or unit multiplier of the ranks, a group
of 7 x 6 = 42. The f76r floor is .0083, not the .0028 in T476's log (`results/t476/run.log`). The class is unchanged.
The correction is kept in `plan.md` under "Amendment". One check also failed on the first run: I had counted four small-E
units in F824 and there are five. The count is fixed and noted in `checks.csv`.

## Units

325 findings read (`screen.csv`). 11 in scope, plus F709 as the control row. 12 rows at finding level, 37 rows in all.

| Finding | Task | Unit and count | Bar | Floor | Class (finding) | Source |
|---|---|---|---|---|---|---|
| F709 | T633 | IT2a, one possible pair | .01 | .0505 | unreachable (control) | `results/t633/README.md:10` |
| F840 | T730 | ZL3b: observed 3 (E 3.0) and 9 (E 9.0), null SD 0, 47 units on 46 pages | .05 | 1.0 | **unreachable** | `results/t730/gate_ZL3b.json`, `t730.md:9-10,20-21` |
| F818 | T729 | GC2a: 0 of 452 pairs reproducible | .05 | 1.0 | **unreachable** | `results/t729/notes.md` |
| F642 | T476 | f76r, 7 entries (sub-unit) | .001 | .0083 | unreachable sub-unit; finding reachable through 3 other lists (floor .000999) | `results/t476/f76r_exact.json` |
| F721 | T641 | five manuscripts, best attainable \|z\| 4.47 to 4.92 (sub-units) | z 5 | none | unreachable sub-units; finding reachable (7 of 12 reach, rule needs 3) | `results/t641/t641.md:27-33` |
| F652 | T574 | pool of 3 lists, 2,000 permutations | .001 | .0005 | reachable (f57v reached it) | `results/t574/t574.json` |
| F743 | T662 | six units, E 1.2 to 2.7 | .01 | plants reached it | reachable | `results/t743/calls.json` |
| F824 | T736 | five units, E 3.7 to 5.5 | .05 | plants reached it | reachable; hand 3 (11 pairs) cannot tell | `results/t743/calls.json` |
| F867 | T775 | 62 movable line-2 openers | .01 | 3 of 20 plants reached it | reachable | `results/t775/t775.md` |
| F874 | T782 | pool of 10 groups, 10,000 draws | .0125 | .0001 | reachable | `results/t782/plan.md` |
| F783 | T702 | pool of 7 pairs, 10,000 shuffles | .05 | .0001 | reachable | `results/t702/plan.md` |
| F651 | T569 | 4 differing rings, rule stops below 8 | .05 | none | cannot tell | `results/t569/results.md` |

Finding class counts: 2 unreachable (F840, F818), 8 reachable, 1 cannot tell (F651), 1 control (F709).
Sub-unit counts: 9 unreachable (f76r; three F840 cells; five F721 manuscripts), 1 cannot tell in F840 (IT2a partner ii), 1 in F824 (hand 3).

## Per item

1. **F840 is unreachable.** T730 uses the same-page exchange of the T721 family. Its 47 units sit on 46 pages, so a page
   holds almost nothing to exchange. The stored null SD is 0.00 for both ZL3b partners and for IT2a's first partner, and the
   observed totals equal the expectation (3 against 3.0, 9 against 9.0, p 1.0000, `t730.md:3,20-21`). The rule's favoring
   row is "(i) exceeds expectation at p < .05" in ZL3b (`plan.md`, verdict table). No total can exceed an expectation the null
   never moves. T743 saw the same cells as weak but through power (0 detections in 17 to 98 completed plants, `results/t743/calls.json`),
   not through the floor. The logged verdict, undecided with "untestable", already says the favored side cannot be reached.
2. **F818 is unreachable.** GC2a marks no drawing gaps. None of T721's 452 post-stem pairs could be placed
   (`results/t729/notes.md`, step 1). With zero pairs p is 1. Logged blocked.
3. **F642's f76r is unreachable alone.** Seven entries give 5,040 orders and 42 of them tie any key. The best p is .0083
   against a bar of .001. T476 saw this and stopped at "untestable". The other three lists have 1.6e11, 2e7 and 1.6e11 order
   classes and 1,000 draws, so the floor is 1/1001 = .000999, just under .001. A stored plant reached exactly that
   (`results/t476/controls.json`). The finding therefore stays reachable. The margin on the bar is 1e-6, so a rule written
   with 999 draws would have lost it.
4. **F721's five manuscripts cannot cross z 5.** Their best attainable \|z\| is 4.47 to 4.92 (`t641.md:27-33`). Seven of
   twelve can, and "ordinary" needs 25% (3 of 12). The control-failed verdict follows from requiring the planted-habit control on
   every manuscript, not from the favoring count. A z bar is counted here as a p bar (plan.md, unit rule 1).
5. **The rest reach their bars.** F652, F874 and F783 by their draw counts. F743, F824 and F867 by stored plants that
   crossed the bar (12 to 17 of about 200 at p < .01 for F743, 44 to 86 of 187 to 200 for F824, 3 of 20 for F867). Those
   show the floor is under the bar. They do not show power.
6. **F651 cannot tell.** The stop at 8 rings is a count gate, and the rule stops before any null is drawn (`plan.md:22`).
   There is no closed form for four rings.

## Draw sweep (exploratory)

All 36 tasks in F600 to F924 whose rule states both a draw count and a p bar. The floor 1/(N+1) is under the bar in every one
except T781, whose 20 draws belong to the gate and not the test (`sweep.csv`). No registered test was limited by its draw count.
The sweep takes the smallest draw count and smallest bar in each rule, so it is a crude screen.

## Limits

* The screen is a reading, not a parse. `screen.csv` lists the reason for each exclusion. A reader who counts "pool" or
  "small" differently will move rows. The two unreachable findings do not depend on that: both were found from stored SD 0 and 0 pairs.
* F840 and F818 are logged undecided and blocked. The hypothesis wording ("had a favoring side its data could not reach")
  is met by them even though the log says as much.
* Stored plants prove reachable, not likely. A reachable row can still have 14% power (T739's E 3.9 case).
* F751, F826 and other control-failed findings were not checked for floors unless their counts were small.

## Open leads

* Add a floor row to each T739-style gate: the null SD and the maximum attainable total. It would have caught F840 and F818 before
  scoring.
* T476's log says 14 tied orders. The stored count is 42. The f76r note in F642 is right (42 of 5,040), the log line is not.
* F651: score the four differing rings with the T527 statistic on a synthetic null to see whether p under .05 is reachable.
