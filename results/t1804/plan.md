# T1804 held-out scoring time

Issue #1412 fixes the commands and output checks. Start at 75adce12.
Profile both commands before editing. Only change the scorer. The
selftest exercises setup and probability checks. The A swap forecast
scores planted targets and measures repeated scoring.

## Controls

Run the baseline selftest first and report the toy normalization check
before the forecast. Keep its stdout as the selftest reference. Compare
A swap stdout with the original section A lines of
`results/heldout_junction_swap_forecast.jsonl`, in file order with
no reformatting. Check that the baseline reproduces those rows.
Also compare scores exactly on synthetic sequences with repeated,
unseen and boundary symbols. Include different orders and vocabulary
sizes. Do not score manuscript targets.

## Timing and decision

Use the same 3.14 interpreter, -B -s, hash seed 0 and nice level 10.
Time fresh processes with elapsed wall time, including startup and
redirected stdout. Exclude profiling and comparisons. Run three pairs
per command, alternating which version goes first, baseline first in
pair one. Report both medians and the median paired percentage change
in time, 100 × (after / before − 1). Negative means faster.

Require exit 0 and byte-identical stdout for every run. Reject a
mismatch or a change to the synthetic scores. Abstain if the baseline
cannot be reproduced, a command fails or a pair is incomplete. Accept
a speedup only if the median paired change for the forecast is negative.
Report the selftest timing separately.
