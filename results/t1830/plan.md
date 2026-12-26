# T1830 ledger checks

## Decision rule

Run the existing ledger, structure, issue and push checks serially.
Use the push report for `origin/main~50..origin/main`, or the available
history if shorter. Count findings from each check's final summary.
Print one line per check and return the largest exit code. Preserve
the push report's zero exit even when it finds a hit. With `--offline`,
skip the issue request and mark that line as skipped.

An unreadable input or failed request must not look like a clean check.
Show an unknown count when no summary is available. Continue the other
checks. Do not change the checkout, refs or issues.

## Controls

Use a temporary copy outside the checkout and local issue data. Run
the planted control first. No manuscript score applies.

| Plant | Expected hits | Expected exit |
|---|---:|---:|
| Missing result file | 1 | 1 |
| Unknown citation | 1 | 1 |
| Open issue for finished task | 1 | 1 |
| Prohibited path in the history window | 1 | 0 |

Require overall exit 1. Also check the history boundary, clean input,
offline behavior without a request, continuation after a failure,
exit precedence and unchanged inputs.

Compare the summary on main at 5f7e5eb9 with all four standalone
commands, including the live issue read. Repeat the controls and
summary and compare reports and exits byte for byte. Pass only if
the counts and exit codes agree. Abstain if the reference checks
cannot run or changing live data prevents a like-for-like comparison.
