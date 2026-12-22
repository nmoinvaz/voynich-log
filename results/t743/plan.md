# T743 plan: which null-side seven-pair calls survive the binomial gate?

Committed before any binomial run. Methods audit: no new observed statistic.

## Units

[units.md](units.md) lists all 104 units with finding, verdict, E, fixed plant, cut, detections, gate call and logged side.
`scripts/t743_units.py` reads them from committed result files.

Findings in scope: F743, F760, F780, F788, F795, F796, F800, F811, F814, F821, F822, F824, F825, F840.

- Every gated seven-pair unit of those findings is listed once per reading. Pooled groups identical to a hand-section group (T701 `*|B`, `*|P`, `*|S`) are dropped, as are Davis-variant groups identical to the main ones.
- Two ungated null-side rows that a finding states as "no tie" are added: F821's label under line (named by the issue) and F811's last word before the stem. Their fixed gate call is "not gated".
- T710 (F802) and T723 (F812) are named by the issue but use no seven-pair total, so they have no unit.
- T658 (F740) tests the seven pairs one by one. T739 (F829) is the method, and T742 (F837) already uses the binomial plant.
- T708 gated ZL3b only. Its IT2a count is ungated and on the excess side, so it is not a unit.

## Binomial gate

T739's design: planted total drawn from Binomial(n, 1.37 E / n), 200 trials, the unit's own exact E, null, plant and level.
A goal at or below the shuffled copy's own total leaves the copy as drawn, so plants only go up.
A trial detects when the plant completes and p is below the level. Power is kept at 160 of 200 (80%).
n is the number of pairs in the unit.

| Units | Code | Null and plant | Level |
|---|---|---|---|
| T705, T721, T724, T726, T730, T732, T736, T737 | `t739_gate.sweep_unit` | page or stratum exchange (`t705_break`), T739's plant (`t708_glance.plant`) | .05 |
| T662 | `t662_turn` | draw within pool; extra hits up to the goal | .01 |
| T668, T701 | `t668_hands` | middle lines shuffled in paragraphs; `plant` | .01 |
| T712 | `t668_hands` | the same | .05 |
| T707 | `t707_position` | lower openers exchanged within language and section | .05 |
| T708 | `t708_glance` | `t705_break.exchanged`; `t708_glance.plant` | .05 |

T662's fixed gate planted its own size, T658's excess per adjacent pair, not 1.37. The issue's rule sets 1.37 here too.

Seeds: T732 and T736 use T739's `SEED + 300 + k` in T739's order, so `results/t739/regate.json` must come out identical.
Unit k of the other tasks, in units.md order, uses seed 743 + k.

## Checks

- Fixtures of t739_gate, plus each adapter task's own fixture.
- Each rebuilt unit's n and E must equal the logged ones, or the run stops.
- First run: T736 hand 2 must give 111 of 200 (ZL3b) and 104 of 200 (IT2a), then all 18 T732 and T736 units must equal regate.json.
- Beside each unit, the plant-free rate P(max(null draw, binomial goal) ≥ cut). A gap from the 200 trials means the plant failed to complete.

## Rule

A unit's call stands if its logged side is excess, or if binomial detection is at least 80%. Otherwise it is flagged weak.

Weak units are reported in two kinds:

- **null**: a count was read and shows no excess. A finding that leans on it gets a qualification.
- **not read**: the gate already withheld the count. Low binomial power agrees with that and qualifies nothing.

findings.csv is not edited.
