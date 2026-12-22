# T796 plan (issue #399)

Rule as in the issue, fixed before running. Method is T785's: each producer runs unedited under the logged-era brace reader, then the current one.

Choices made before running:
- `scripts/t796_rerun.py` rewrites the brace line in `vx.py` and in `t130_133.py` (zl_lines) in memory only, so T138 and T154, which read through zl_lines, get the logged-era reading too. T785's wrapper patched vx only.
- Reproduction check: the discard output is compared with the producer's logged result file, section by section for the task. A producer that does not reproduce is reported, and its current-reader result is judged against the discard result, not the logged one.
- Verdict call: apply each finding's own rule from its row in findings.csv to the current-reader numbers, and to the discard numbers; a verdict changes only if the rule's call differs.
- 16 jobs (8 producers, 2 readings), 4 at a time at nice -n 10.
