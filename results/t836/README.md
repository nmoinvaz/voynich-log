# T836: are verdicts mapped the same way from rule call words?

Records audit of tasks T600 to T835. Nothing rerun, no verdict edited, no record file touched (hashes checked).

## Verdict: refuted

By the rule fixed in `plan.md`, a call word is consistent only if every task that reached it logged one verdict (or states why not). The decision figure is 82.8%, under the 90% bar. One word carries the miss: `untestable`.

| Variant | Consistent / tasks | Share |
|---|---|---|
| A, decision (kinds C and V, `(exploratory)` label excuses a deviation) | 135 / 163 | 82.8% |
| B, call words only (kind C) | 101 / 129 | 78.3% |
| B2, call words reached by 2 or more tasks | 64 / 92 | 69.6% |
| W, worst case (20 tasks with no call reached counted inconsistent) | 135 / 183 | 73.8% |
| A with the `(exploratory)` excuse withdrawn (S2) | 119 / 163 | 73.0% |
| T, task-level: only tasks that depart from their word's reference verdict count (not the rule's reading) | 127 / 129 | 98.4% |

Row T (S2 reading: 121 / 129, 93.8%) is not the rule. It shows what drives the result: two tasks, T662 and T827, depart without a stated reason, and under the rule's word-level reading they make all 28 tasks that reached `untestable` inconsistent. Under the task-level reading the hypothesis would stand.

## What the record shows

- 129 tasks reached a call word outside the eight. 34 more named one but reached a verdict word. 20 reached no call because a power or control gate failed. Items: `items.csv` (one row per task, 236 rows, tasks.csv and findings.csv lines in each).
- Positive and null-side call words map cleanly: `flag` 10 of 10 supported, `shared` 7 of 7, `glance holds` 3 of 3, `partial` 4 of 4 undecided, `do not carry` 2 of 2 refuted. All in `words.csv`.
- `untestable` (28 tasks): 25 undecided, T662 (F743, findings.csv:744) and T827 (F915, findings.csv:916) control-failed, T756 (F848, findings.csv:849) exploratory. The rules say the same thing: a plant found in fewer than 16 of 20 is untestable. Neither finding says why it left the usual mapping. T761, T775 and T777 say "(exploratory)" and stayed undecided, so the label is not a reliable excuse.
- `mixed` (16 tasks): 10 undecided, 5 exploratory (each finding opens "(exploratory)"), 1 made (T611: caveats say "descriptive"). Consistent only if the label and "descriptive" count as reasons (S1).
- `neither` (T768, T769 and T771): the finding F860 states that the call has no verdict word and keeps undecided (caveats, T818). T769 and T771 are exploratory by label. T769's call is read from numbers, not named in the finding.
- The larger split is not a call word. Power-gate failures in T600 to T687 were logged control-failed in 19 of 19 tasks that name no call ("could not be scored", kind N). From T689 they are logged undecided under the word `untestable`. Same situation, two mappings; the later rules named the word.
- Six audit tasks (T648, T743, T757, T803, T804, T818) classify many items and name no task-level call (kind L). They logged made, supported, exploratory, supported, supported, supported. Left out of the denominators (Amendment B).
- Eight tasks have no finding (T601, T605, T682, T684, T780, T821, T834, T835), six defer their rule to plan.md (T620 to T625), 18 name no call word (kind D), 14 name call words but no reached call can be read (kind U), and T830's rule is silent on its gate (kind S).

## Limits

- One reader coded the table (`CODING` in the script); evidence cues are checked as verbatim strings in findings.csv, rule words as strings in tasks.csv. Reading a call from a finding is a judgment, and 14 tasks are kind U because I could not make it.
- Issue amendments are not visible here; only the filed rules count. T815's call word `system-incompatible` comes from `results/t815/plan.md:59`.
- Amendment B was made after the first run (listed in `plan.md`, first-run numbers in `run_log.md`). The headline did not change side.

## Files

- `plan.md`, `items.csv`, `words.csv`, `summary.json`, `checks.csv` (1,099 checks, 0 fail), `checks_mutant.txt` (a planted wrong cue is caught), `mapping.md`, `run_log.md`
- `scripts/t836_callwords.py`: `cd ~/v/vr && nice -n 10 python3 -I -B -u ~/w439/scripts/t836_callwords.py ~/w439 ~/w439/results/t836`

## Open leads

- File the mapping in `mapping.md` in each rule. In particular name what a failed plant gate logs (undecided) and what a failed positive control logs (control-failed).
- T662, T827 and T756 could get a pointer caveat. The coordinator decides.
