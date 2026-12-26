# T1826 issue consistency plan

Use tasks.csv at d0a6ee05. This is a read-only build check. No manuscript
score applies. Run the positive control before checking live issues.

## Decision rule

Read every page of open and closed issues in nmoinvaz/voynich-log.
Exclude pull requests. Match an initial uppercase T followed by digits
and a word boundary, using the exact ledger ID. Count titles without
such a prefix separately. Check every task, including backfilled rows.

Report one hit per missing or multiply matched task. For multiple
matches list all issue numbers. Check each matched issue independently.

- Flag an open issue for a done, dropped or superseded task.
- Flag a closed issue for an open or running task. Other statuses have
  no state rule.
- Flag a running label on any known task whose status is not running.
  Compare the complete label name without regard to case.
- Flag each leading task ID absent from the ledger. Do not infer a
  status for it.

List hits in numeric task and issue order and total each kind. Exit 1
for any hit and 0 for none. Abstain with exit 2 on a failed request,
unreadable data, malformed rows, repeated issue numbers or duplicate
ledger IDs. Do not change any issue, label or ledger row.

## Controls and verdict

Use saved issue data and temporary ledger copies outside the checkout.
Plant a missing issue, multiple matches, an open issue for finished
work, a closed issue for active work, a stale running label and an
unknown task. Require exactly those six diagnostics and exit 1.
Check all specified statuses, ignored titles, pull requests, valid
matches and malformed inputs separately. Expect clean data to exit 0.

Run twice and compare outputs and exits byte for byte on identical
inputs. Pass only if the controls and repeat checks agree. Report every
live hit without fixing it. Separate the build and consistency verdicts.
