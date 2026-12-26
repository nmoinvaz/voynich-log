# T1817 ledger check plan

Use the ledger at 6284e729 on main. This is a build check. No manuscript
score applies. Run the controls before checking main. Leave both ledgers
unchanged.

## Decision rule

Report every hit in row order within each file. Use record numbers with
the header as record 1. Exit 1 for any hit and 0 for none.

- Flag repeated task IDs and repeated finding IDs after the first use.
- Compare adjacent finding numbers numerically. Flag decreases separately
  from repeats. Allow gaps. Flag a finding ID without F and decimal digits.
- Check every finding's task ID against all tasks. Check each space-separated
  finding ID on done tasks against all findings.
- Check each comma-separated result path against the tracked files at the
  checked-out commit. Trim surrounding spaces. An empty field names no file.
  Report a directory reference separately in the summary if it fails the
  exact file check.
- Freeze the statuses used by tasks.csv at this revision. Accept blocked,
  done, dropped, open, queued, running and superseded.

## Controls and verdict

Use a temporary ledger copy outside the checkout. Plant one duplicate
task, one unknown status, one missing finding on a done task, one duplicate
finding, one decrease, one missing task and one untracked result. Require
exactly those diagnostics and exit 1. Report this positive control first.

Require a clean copy to exit 0. Include multiple links, multiple paths,
a blank result, an unfinished task and a numeric ID crossing a digit
boundary. Require an unreadable input or missing required column to
give exit 2. Abstain on input, tracking or fixture failure.

Run twice and compare reports and exits byte for byte. Pass the build only
if the controls pass and both runs agree. List every main hit without
repairing it. Judge ledger consistency separately from the build.
