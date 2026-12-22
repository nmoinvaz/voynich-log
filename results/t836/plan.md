# T836 plan: are verdicts mapped the same way from rule call words?

Written before any check. Records only. Nothing is rerun, no verdict is edited, no manuscript text is touched.

## Hypothesis
Rules that name outcomes with words outside the eight verdict words were logged with one consistent verdict per call word in at least 90% of such tasks.

## Scope
- Tasks T600 to T835 in `tasks.csv` (236 ids).
- In scope when the task has at least one row in `findings.csv` (joined on `task_id`). Tasks with no finding (dropped, superseded, queued, running) are listed in `items.csv` as `no_finding` and left out of the count.
- Verdict words: blocked, control-failed, explained-by-control, exploratory, made, refuted, supported, undecided.

## Procedure
1. Candidate extraction (script, mechanical). From each rule, collect words that sit in an outcome position: quoted words, words after `reads`, `read`, `call`, `calls`, `called`, `names`, `outcome`, `verdict`, `says`, and the tail of lists "X if ..., Y if ..., Z otherwise". Drop verdict words and ordinary rule vocabulary (stop list in the script). The list is only a prompt for the next step.
2. Manual adjudication (one reader, recorded per row). For each task the reader reads the full rule and decides: (a) `verdict_only` (every outcome is a verdict word, or a verdict word with a gate), or (b) `call_words` (list of outcome words outside the eight). A word counts as a call word only when the rule says the result is that word (a label for an outcome), not when it is a measured quantity or a description of data. Every adjudication carries the `tasks.csv` row id and the reader's quoted fragment.
3. For each call_words task, find the call reached, in this order: the finding text and `key_numbers` in `findings.csv`; then `results/tNNN/README.md` or the file named in `result_file`. Record the file:line or row id. If no call can be read, mark `call_unreached` (not counted in the denominator, counted in a sensitivity bound).
4. Record the logged verdict (`findings.csv` verdict). A task with several findings uses the one whose finding text names the rule's call; if still several, the row whose `result_file` is the task's README.
5. Group by call word (lowercased, hyphens kept). A call word is consistent if every task that reached it logged the same verdict, or each differing finding states why (a sentence in finding, caveats or controls that names the rule/call and explains the gap). A word reached by one task is trivially consistent and flagged `single`.
6. A task has a consistent mapping if every call word it reached is consistent.

## Decision rule (fixed)
- Denominator: tasks with call words and a reached call.
- supported if consistent tasks / denominator >= 0.90.
- refuted otherwise.
- Reported beside it, not used for the verdict: the same ratio over call words reached by two or more tasks only (the part that can fail); a worst case counting `call_unreached` tasks as inconsistent.
- undecided is not an available outcome unless the denominator is under 10, then untestable.

## What would favor this over the strongest alternative
The alternative is that the same call word was sent to different verdicts depending on who filed the task. The audit favors the hypothesis only if the multi-task call words (for example `neither`, `flag`, `allowed`) map to one verdict each. Singletons cannot separate the two, so they are shown separately.

## Checks (can fail)
- C1 every in-scope task has one row in items.csv and its tasks.csv id exists.
- C2 every row cites a tasks.csv row and, when a call is reached, a findings.csv id and a line or file.
- C3 each logged verdict in items.csv equals the verdict in findings.csv for the cited id.
- C4 each quoted rule fragment occurs verbatim in the cited tasks.csv rule.
- C5 each call word cited occurs in the cited rule fragment or the finding text.
- C6 no call word in the table is one of the eight verdict words.
- C7 the headline ratio recomputed from items.csv equals the one reported.
- C8 the script does not read tasks.csv or findings.csv for writing (hash before and after).

## Limits
- GitHub issue amendments are not visible to the sprite; only the filed `tasks.csv` rule counts.
- Adjudication by one reader. Labels chosen after seeing results are marked exploratory.
- The mapping table at the end is a proposal, not a record edit.

## Amendment A (before any count was computed; coding of reached calls was done first by reading, counts after)
- Call-word reading: words such as `favored`, `untestable`, `mixed`, `partial`, `between`, `replicated`, `shared`, `glance holds`, `flag` count as call words, because they are outside the eight. `exploratory` and `made` are verdict words.
- Each task gets a `kind`: `C` (reached a call word outside the eight), `V` (reached a verdict-word outcome, though the rule also names call words), `N` (no call reached: a control or power gate failed), `U` (rule names call words, reached call unclear), `D` (rule names none, or only describes), `X` (rule deferred to plan.md), `no_finding`.
- Variants: **A** (decision, as in Decision rule above) uses kinds C and V. **B** uses kind C only, the real test of call words. **B2** is B limited to words reached by two or more tasks. **W** (worst case) adds kind N tasks as inconsistent.
- Reference verdict per word: the commonest verdict among tasks that are not excused; a task is excused when its finding, caveats or controls contain the cue phrase recorded in `explained_cue`. A word is consistent when every non-excused task logged the reference verdict (a tie makes it inconsistent). A task whose finding carries only the label `(exploratory)` counts as excused in the decision (S1); variant S2 withdraws that excuse.
- A kind V task is consistent when its logged verdict equals the verdict word it reached, or it is excused.
- Multi-finding tasks: the finding that names the rule's call is the primary row; the others are listed in `note`; if a second finding names a second call word, the task carries both (`word@finding`).
- Sprite limit: the call-word lexicon was read from the filed rules by one reader; a rule that names none is kind D.

## Amendment B (after the first run, labeled exploratory; made before the headline was written)
- First run coded six audit tasks (T648, T743, T757, T803, T804, T818) with one pseudo call word `per-item tally`. That word is mine, not the rules'. Each of those rules classifies many items and names no single call for the task. They move to kind `L` (item-level labels), outside every denominator, and are listed in the README.
- T827 moves from kind `V` to kind `C` (`untestable`): its rule says "a failed gate is untestable", and the gate failed.
- No other coding changed between the first and second run. The first-run headline (A 79.9%, B 74.8%) is kept in `run_log.md`.
