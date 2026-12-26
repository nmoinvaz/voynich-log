# T1823 run branch report plan

This is a read-only build check. No manuscript score applies. Freeze the
advertised main and runs/ tips from origin and use tasks.csv at that main
commit. Report each run once, in name order, with the tip and UTC commit
date. Use a single task number in the name, including run suffixes such
as t1821a. Keep unknown, ambiguous and unfinished tasks.

## Decision rule

Compare the run tip with its latest ancestor on main's first-parent line.
For a tip directly on that line, use its first parent. A fast-forward
leaves no record of the original fork. Report that scope explicitly.
Compare exact paths, file modes and object IDs. Treat a rename as removal
and addition.

For each net change report whether the tip version reached main from
the fork onward, and separately whether it still matches. Count a later
removal only if the same version was first present on main and the path
is now absent. A path missing throughout does not qualify. A later edit
keeps the branch even when main contains its history.

Count commits outside main's ancestry with at least one first-parent
change whose resulting path state never appeared on main since the fork.
This accepts copied changes without matching commit IDs. A squashed-away
intermediate version can require review. Count each commit at most once.

Mark deletable only for done, dropped or superseded tasks with no missing
commits and every net change matching now or covered by later removal.
Never delete or push. Keep unrelated histories. Abstain on incomplete
history, unreadable refs or an invalid ledger. Never infer absence from
a missing object.

## Controls

Run in a temporary clone before reporting origin. Expect a merged result
to qualify. Keep a merged result later edited, a new file missing from
main, a running task and an unknown task. Also test removal after a match,
a copied change, and more than one missing commit. Check that no refs
or working files change. Run twice against identical inputs. Require
byte-identical reports, totals and exits, and list all branches in the
snapshot. Pass only if all expectations hold.
