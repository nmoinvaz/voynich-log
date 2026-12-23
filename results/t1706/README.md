# T1706: independent recount of T1686

Issue #1310. **Verdict: supported.** Every deciding value of T1686 reproduces within the tolerance
frozen in `plan.md`, both gates come out the same, and the call follows: the run-length lean does not
follow page size (`refuted`).

## Deciding values

"Blind" is this recount's own pipeline, saved and pushed before any reviewed script was opened.
"Matched" is the same recount with the reviewed code's conventions for the steps left open.

| Row | Value | Target | Blind | Matched | Tolerance | Result |
|---|---|---|---|---|---|---|
| 1 | pages in the pooled rho | 53 | 53 | 53 | exact | pass |
| 2 | pooled rho | .239 | .2393 | .2393 | .0005 | pass |
| 3 | within language x section null mean | .282 | .2797 | .2816 | .0048 | pass |
| 4 | two-sided p | .614 | .6061 | .6143 | .053 | pass |
| 5 | forecast copies p < .01, of 1,000 | 1000 | 1000 | 1000 | 4.5 | pass |
| 6 | forecast gate | pass | pass | pass | same | pass |
| 7 | control copies p < .01, of 20 | 20 | 20 | 20 | 4.4 | pass |
| 8 | control gate | pass | pass | pass | same | pass |
| 9 | null arm copies p < .01, of 20 | 0 | 0 | 0 | 4.4 | pass |
| 10 | `e` score p | .650 | .6481 | .6495 | .053 | pass |
| 11 | `i` score p | .252 | .2516 | .2518 | .038 | pass |
| 12 | `GC2a` forecast copies p < .01, of 1,000 (not blind) | 264 | | 264 | 79 | pass |
| 13 | call | refuted | refuted | refuted | same | pass |

With the reviewed conventions, the pooled score values, the forecast's largest p and rho range, and
all 40 control and null-arm draws agree with the committed JSON to 1e-9. So do the `GC2a` forecast's
four summary values. `checks.csv` holds 74 numbers, none failing.

## Asked beside the verdict

* **`GC2a` forecast with no language page minimum: 264 of 1,000, unchanged.** `GC2a`'s two languages
  have 4 and 57 scored pages, so the minimum of 3 drops nothing. The failure comes from the minimum
  being too low to drop the 4 A pages, not from having one.
* Recount's addition: with the `GC2a` A pages dropped, the forecast gives 1000 of 1000. This bears out
  T1686's remark that a higher minimum would likely avoid the failure. `GC2a`'s page scores against
  size were not computed.

## Steps the rule leaves open

`unstated.csv` lists them. The ones that change a printed number:

| Step | Taken (reviewed code) | Other reading |
|---|---|---|
| minimum scored pages per language | 3 (T1686 plan, not the task rule) | no minimum: `IT2a` rho .718, p .614 |
| null mean | tanh of the mean z: .282 | mean of rho: .280 |
| two-sided p | twice the smaller tail: .614 | share at or beyond \|rho\|: .694 |
| page order fed to the shuffles | page ids sorted: p .614 | file order: p .606 |
| base odds of the planted redeal | intercept: largest p .0076 | K/(N-K): .0072 |
| standardizing words per line | population sd, 55 pages: largest p .0076 | sample sd .011; B pages only .0002 |

None changes a gate or the call.

## Slips and limits in the target

* `GC2a-n.txt` has no `<->` or `<~>` mark, so T1686's gap rule removes nothing there. `GC2a` page size
  counts lines broken by drawings as full. Neither the plan nor the report says so. `IT2a` is not
  affected.
* The task rule does not state the 3-page minimum per language. The plan does. Without it, 2 language A
  pages would move the `IT2a` rho from .24 to .72, though not its p.
* "Null mean" in the report is the tanh of the mean Fisher z. The report does not say which mean it is.
* The issue's header asks for surface-laptop-4 and Python 3.10. This run used a Mac and Python 3.14, as
  assigned.

## Exposure before the blind push

* Read: the README.md and plan.md of T1686, T1679 and T1630; `pairs.md` of T1639; the T1663 and T1600
  plans; the task rows of T1630, T1679, T1686 and T1706; the issue. The T1686 report prints every
  target, so the recount is blind to code and JSON, not to targets.
* Saw: the file names in `results/t1686/` and `results/t1679/`, recent commit titles, and the layout of
  `IT2a-n.txt`.
* Not opened: any t1686, t1679, t1630, t1663 or t1639 script or JSON output, and no runner's notes. A
  memory index of one-line titles is loaded by the session itself; none of its lines concerns these
  tasks' values.

## Commands

From the worktree root. `dl` is a link to the data folder. All under `nice -n 10`, one process at a
time, Python 3.14, standard library.

| Command | Exit |
|---|---|
| `python3.14 -B -s scripts/t1706_recount.py dl results/t1706` | 0 |
| `python3.14 -B -s scripts/t1706_compare.py dl results/t1706` | 0 |
| `python3.14 -B -s scripts/t1686_t1630check.py` (target's own check, after the blind push: 0 differences) | 0 |
| repeat: recount under `PYTHONHASHSEED` 0 to 4 into `<scratch>`, `cmp` | 0, 0 differences |
| repeat: compare under `PYTHONHASHSEED=0` into `<scratch>`, `cmp` | 0, 0 differences |

The compare script imports `t1706_recount.py` and reads T1686's, T1663's and T442's committed JSON.
