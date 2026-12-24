# T1708 · Independent recount of T841

[Plan](plan.md) · [Blind values](blind.csv) · [Checks](checks.csv) · [Inventory](inventory.csv)

**Supported, under the reviewed code's conventions.** A recount from T841's
README, plan and task row alone did not reproduce the counts (blind.csv: 32 of
44 rows fail). Reading T841's loader afterward showed three steps the plan
leaves unstated. With them, all 44 deciding rows plus the toy and replay checks
pass (checks.csv: 0 FAIL). The plan is under-specified; T841's numbers follow
from its rule once those steps are fixed.

## Result under the reviewed conventions

| Reading | Scope | Paragraphs | Pairs | S | Exact null | Reduction | Shuffle p | Match |
|---|---|---:|---:|---:|---:|---:|---:|---|
| ZL3b | Pooled | 258 | 1,628 | 2.916 | 4.411 | 33.89% | .0001 | yes |
| IT2a | Pooled | 258 | 1,588 | 2.936 | 4.455 | 34.10% | .0001 | yes |
| ZL3b | A | 123 | 740 | 3.054 | 4.785 | 36.17% | | yes |
| ZL3b | B | 135 | 888 | 2.802 | 4.100 | 31.66% | | yes |
| IT2a | A | 121 | 710 | 3.032 | 4.778 | 36.54% | | yes |
| IT2a | B | 137 | 878 | 2.858 | 4.194 | 31.86% | | yes |

Short paragraphs omitted: 452 (ZL), 486 (IT). Empty interiors: 0, 0. Both
match. Shuffles: 9,999 each, 0 at or below the observed sum (p at the floor,
.0001 in both), judged with the pooled-SE rule: tolerance .00045, difference 0.

| Gate | T841 | Recount | Tolerance | Bar |
|---|---:|---:|---:|---|
| ZL negatives called of 100 | 4 | 3 | 10.89 | met |
| ZL plants called of 100 | 100 | 100 | 4.47 | met |
| IT negatives called of 100 | 3 | 6 | 12.20 | met |
| IT plants called of 100 | 100 | 100 | 4.47 | met |

Deciding rows: pooled and A/B rows (exact), omitted counts, the gate counts and
bars, shuffle p and the call (p <= .05 in both readings supports). The
README's own rule makes only the pooled rows decide the call. The A/B rows
were also required to match because the task hypothesis lists them. Gate
controls ran before scoring and passed.

## Unstated steps

| Step | Plan says | Reviewed code | Effect on counts |
|---|---|---|---|
| Non-P line (label, `*L0`) between two P lines of a page | "Never bridge a break"; marks are `<%>` and `<$>` | Skips it. Non-P lines are not in the paragraph list (t794_paragraphs.py:14, :30) | Needed. Treating it as a break gives ZL 254 paragraphs and 1,578 pairs (258 and 1,628 logged); IT 255 and 1,541 |
| Apostrophe | Nothing | Stays a glyph of its own, splitting letter runs (t832_gate.py:21, t442_ivtff.py:22) | Needed for ZL: with the skip alone S is 2.911 and null 4.412 |
| fRos page | Nothing | Excluded; reader only takes `f\d+[rv]\d?` pages (t442_ivtff.py:17, t841_gate.py:64) | Four short fRos paragraphs fewer (short 456 to 452); no kept paragraph |
| Letters inside `{...}` | Nothing | Braces dropped, letters kept (t442_ivtff.py:22) | Deleting them gives ZL S 2.990, reduction 32.57%, no match. The committed loader reproduces the log, so no old-loader judgment is needed |
| `[a:b]` | Nothing | First alternative | Same as mine; second alternative changes ZL S to 2.920 |
| Glyph units | "T832 units" | `cth ckh cph cfh ch sh` one glyph, `@nnn;` one, `?` one, run joined across words | Same as mine |
| Short paragraph | "at least four interior" | `len(part) < 6` (t841_gate.py:37) | Same |
| Paragraph marks | "explicit" | Text marks only; `@` locus marker ignored in explicit mode | Same; locus marks give 215 paragraphs |

These are plan defects, not failing checks. The first row is the concrete
case behind the blind failures (blind.csv:2-35). On ZL f76r, label lines at
f76r.4, .7, .10 (among others) sit inside one paragraph. As a break they cut the page into
short pieces and keep two paragraphs (5 and 4 interior lines); skipped, they leave
one 29-line paragraph (27 interior) besides those two. Failing blind rows:
blind.csv lines 2-7, 9-24 and 26-35 (counts, S, null, reduction, omitted).

## Method notes

- Own script `scripts/t1708_recount.py` and `scripts/t1708_judge.py`; Python
  standard library, 4 processes under nice 10. Shuffle draws use
  `random.Random` string seeds, not T841's NumPy streams, so only the
  pooled-SE tolerance applies. Ran on Python 3.13.17 (the task names 3.10).
- Two full runs, PYTHONHASHSEED 0 and 3, were byte-identical in every output.
  No value depends on set or dict order.
- Toy (toy.csv, 27 rows): exact mean against all permutations of four tied
  multisets, reversal, page and mark breaks, empty and short rejection,
  non-P skip and apostrophe glyph under the reviewed mode, glyph units.
- The plan was not committed (no commit rights here). Its sha256 before the
  addendum was `eed5467c9f0ae51da1d4bbd52b76a8d1ad81ea4e18bd1d31c31982c0441982b4`.
- The call depends on Monte Carlo draws only through the floor: observed sums
  of 4,748 (ZL) and 4,662 (IT) fell below every one of 9,999 shuffles. The
  exact null means do not depend on draws.
- This confirms the arithmetic of T841, not its reading of the mechanism. As
  T841 says, the test cannot separate space beside drawings from writing habit.
