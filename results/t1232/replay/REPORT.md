# T799 report: does B's three-word excess sit within quires or across them? (exploratory)

Plan hash: `7b1c213521fa8e2517ca2f97a7b2cd70036b1795626112213830902444265723`. Plan, plant rates and both gates were committed before any observed class count. The issue's 200 bases became 1,000 before anything was observed.

## Call: **untestable**

Both plants miss their gate in both readings, so by the rule no call is made. The observed counts below are descriptive only.

## Plant rates (10 paired bases, Random(7990); target: the issue's excess added to the cross-page slot total)

| Reading | Plant | Target added | Rate | Added at the rate |
|---|---|---|---|---|
| ZL3b | local | 24 | 0.00208 | 24.2 |
| ZL3b | wide | 24 | 0.00151 | 23.9 |
| IT2a | local | 15 | 0.00097 | 15.6 |
| IT2a | wide | 15 | 0.00081 | 15.3 |

## Null: 1,000 Eulerian-trail bases per reading

| Reading | Class | Null mean | Null sd | Bar (95th pct) |
|---|---|---|---|---|
| ZL3b | same quire | 73.0 | 10.0 | 90.0 |
| ZL3b | other quire | 24.8 | 5.7 | 35.0 |
| ZL3b | same sheet | 19.4 | 5.1 | 28.0 |
| ZL3b | other quire, same hand | 19.3 | 5.0 | 28.0 |
| ZL3b | other quire, same section | 7.7 | 2.7 | 12.0 |
| IT2a | same quire | 72.2 | 9.9 | 89.0 |
| IT2a | other quire | 18.9 | 4.9 | 27.0 |
| IT2a | same sheet | 17.6 | 5.1 | 26.0 |
| IT2a | other quire, same hand | 12.9 | 4.2 | 20.0 |
| IT2a | other quire, same section | 6.8 | 2.6 | 12.0 |

## Gate: 20 planted bases per plant, 16 of 20 needed

| Reading | Plant | Passes when | Detected | Gate | Planted with X_same above bar | Planted with X_other above bar | Added to same (mean) | Added to other (mean) |
|---|---|---|---|---|---|---|---|---|
| ZL3b | local | X_same above its bar | 15/20 | fail | 15 | 0 | +23.9 | -2.4 |
| ZL3b | wide | X_other above its bar and X_same not | 5/20 | fail | 9 | 13 | +12.1 | +11.7 |
| IT2a | local | X_same above its bar | 5/20 | fail | 5 | 0 | +13.3 | -0.2 |
| IT2a | wide | X_other above its bar and X_same not | 8/20 | fail | 2 | 10 | +6.2 | +7.6 |

## Observed classes (descriptive; no call)

| Reading | Class | X | Null mean | Bar | E | Against the bar | Kind |
|---|---|---|---|---|---|---|---|
| ZL3b | same quire | 99 | 73.0 | 90.0 | +26.0 | above | main |
| ZL3b | other quire | 21 | 24.8 | 35.0 | -3.8 | not above | main |
| ZL3b | same sheet | 28 | 19.4 | 28.0 | +8.6 | not above | beside |
| ZL3b | other quire, same hand | 18 | 19.3 | 28.0 | -1.3 | not above | beside |
| ZL3b | other quire, same section | 6 | 7.7 | 12.0 | -1.7 | not above | beside |
| IT2a | same quire | 96 | 72.2 | 89.0 | +23.8 | above | main |
| IT2a | other quire | 16 | 18.9 | 27.0 | -2.9 | not above | main |
| IT2a | same sheet | 31 | 17.6 | 26.0 | +13.4 | above | beside |
| IT2a | other quire, same hand | 15 | 12.9 | 20.0 | +2.1 | not above | beside |
| IT2a | other quire, same section | 6 | 6.8 | 12.0 | -0.8 | not above | beside |

## Notes

* **Untestable.** The book-wide plant is found jointly (X_other above, X_same not) in 5 of 20 (ZL3b) and 8 of 20 (IT2a); the local plant in 15 of 20 and 5 of 20. Nothing here separates the classes at the size the issue set.
* Why the book-wide gate fails: the null puts 75% of recurring slots in the same-quire class (a slot is same quire if any partner shares its quire, and quire M alone holds 20 of 59 pages). A book-wide plant of the excess size therefore adds +12.1 to same and +11.7 to other in ZL3b, and the same class has the larger spread (10.0 against 5.7), so it often clears its bar too.
* The local gate is near the edge in ZL3b (15 of 20, 16 needed) and far from it in IT2a (5 of 20): the IT2a excess is +15 against a same-quire spread of 9.9, and the plant added +13.3 to same.
* Descriptive only: in both readings the whole observed excess is in the same-quire class (E +26.0 ZL3b, +23.8 IT2a, both above their bars) and the other-quire class is at or below its null (-3.8, -2.9). The totals match T790's B excess (120 and 112; the script asserts it). This is the pattern a same-quire call would have had, but it cannot be called: the gate shows that a book-wide excess of this size would also leave E_same above its bar about half the time in ZL3b (9 of 20).
* Beside, no gate, no verdict: same sheet is above its bar in IT2a and at it in ZL3b; other quire with the same hand, and within the same section, are at or below their nulls.
* Quire M holds all 19 B pages of section B (and one T page), so on M's pages same quire is also same section; herbal quires D, E, F, G, H and Q hold 32 section-H pages. The classes cannot separate quire from section on M, and the other-section beside is mostly one herbal quire against another. Copying, one writing session, topic and phrase memory are not told apart by anything here.
* A design that could answer: per-quire excess with each quire's own null (E by quire), or a plant that holds the same-quire share of pairs equal to the null's. Not run.
* Exploratory. B only; the quire partner rule (any partner in the quire) makes the same-quire class large by construction. Scaled bars proved lenient in T719 and T720 (Bibles clear them).

