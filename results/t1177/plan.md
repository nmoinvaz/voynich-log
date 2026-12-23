# T1177 · Replay of T748 (#780)

Replay the entire doubtful-space provenance audit. The earlier work on
T727 and T735 rules out a blind recount by this runner.

## Inputs and budget

Use voynich-log at `f0db590f31e72434bfef1b1cb43dbcf2f11e50b6` and
voynich-research at `816e49d80f5451d258511b551060feb070ea9d41`.
Use the cached GC2a file (SHA-256
`b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f`)
and the nine editions in [the manifest](../t748/sources.md).
No new downloads. Python 3.14.7 with NumPy 2.5.4 for the marks script.

Reading, hashing and inflating E6 took 4.77 ms at nice 10 before the
replay. Allow five minutes for all readers, searches and fault checks
on one worker. No subset or random draws.

## Commands

From the worktree root, after pushing this plan, run

```sh
nice -n 10 bash scripts/t1177_replay.sh
git diff --exit-code HEAD -- scripts/t748*.py results/t748
```

[Exact commands and arguments](../../scripts/t1177_replay.sh).
The wrapper exports the original scripts and manifest to a new temporary
tree. It supplies no saved result. The original scripts write to their
usual relative paths there. Only the regenerated files and graph stdout
go into `results/t1177/replay/`. Use a fresh worktree for a repeat.

## Decision

Stop before scoring if the inventory, hashes, fixtures or gate comparison
fail. Require all six deliberate faults in T748's README to stop for their
specified reason. Compare every byte of the gate, tables, both CSVs,
positive locations and SVG. Check the graph counts against the table.
Check F844 and the report against the regenerated counts, including
unique early sites by reader, exceptions and percentages. Check the
stated cutoffs against the script and dates against the manifest.
Identify input metadata and historical notes separately.

Support the replay if all decisive values and the verdict agree exactly.
Report every differing file and both line numbers for any mismatch.
Host information in the SVG cannot decide the result. Refute on a
decisive difference. If the scripts cannot run, report what is missing
and leave the replay undecided. Reproducing the tables cannot establish
whether the transcribers copied one another.

## Dependency correction before scoring

The first invocation at `fc676815` exited 1 before the gate.
`scripts/t667_length.py` line 13 loads `results/t663/tables.md` on
import. Include that file from the same base in the scratch export.
No T748 results are supplied. The scope, commands and rule stand.

The second invocation at `f11a3ac1` exited 1 during the gate.
`scripts/t744_shared.py` line 61 requests the GC mapping through
`scripts/t442_load.py` line 18. Export the committed
`results/t442/t442b_tables.json` too. No comparison has run.
