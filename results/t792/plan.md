# T792 plan (issue #395)

Code audit. Rule fixed before running, as in the issue. No producer is rerun and findings.csv is not edited.

Choices made while running, before any count was seen:
- The repo has one bulk commit (ad89c981) that already holds the fixed code, so the change point comes from tasks.csv (T155) and README.md, not git log.
- Seeds for the call graph are vx.lines and t130_133.zl_lines, the two readers T155 changed. Readers that still discard braces (repeat_screen, T086 rows, T127 para_lines, T294 loci) are not seeds.
- Pre-fix findings are F001-F151 (tasks T001-T154, all dated 2026-12-17/18). F152 is T155.
- Tier A: a script reaching a seed matches the finding's result file. Tier B: only a task or T763 candidate script reaches one.
- Spelling shift is counted per unit: a unit counts if its word differs, appears, or disappears between the two readings. T763 counted membership only, so its counts are lower for the same units.
- A finding's share is its largest mapped T763 unit in ZL3b. A finding with no mapped unit gets the corpus-wide word-token share.
