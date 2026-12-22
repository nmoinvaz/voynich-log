# T792: findings logged before vx.lines kept brace letters

**Answer.** The change is task T155 (2026-12-18), not a git commit: the repo's only commit touching `scripts/vx.py` is the bulk import `ad89c981`, which already has the fix. Of the 151 findings logged before it (F001-F151), 112 came from scripts that reach a changed reader, and 10 of those have a position unit with more than 2% of units respelled in ZL3b (IT2a has no braces, so it shifts nothing).

| Acceptance item | Result |
|---|---|
| Change commit | none per change; task T155 in `tasks.csv` (2026-12-18, finding F152), `README.md` line 24, `results/t153_before_ligature_fix.md`; bulk commit `ad89c981` already holds the fix |
| Scripts reaching a changed reader | 327 (`scripts.csv`): 100 via `vx.lines`, 227 via `t130_133.zl_lines`; 50 call a seed directly, 277 through a wrapper (e.g. `mx.voynich_text`, `t414_load`, `t328_gap_junction`) |
| Pre-fix findings | 151; tier A 88, tier B 24, no changed reader 39 (`prefix_findings.csv`) |
| Word tokens respelled, ZL3b | 355 of 34,281 (1.04%); 254 respelled, 10 only with letters, 91 only without |
| Word types new with letters, ZL3b | 212 of 6,864 (3.09%) |
| IT2a | 0 braces in the file, 0 units shifted |
| Per-finding counts | `finding_counts.csv` (112 rows); per-unit counts `units.csv` (ZL3b and IT2a, scopes All/A/B) |
| Flagged above 2% | 10 (`flagged.csv`): F050, F095, F106, F112, F119, F123, F124, F125, F138, F150 |

Flagged findings:

| Finding | Task | Verdict | Largest unit (ZL3b) | Shifted | Share |
|---|---|---|---|---|---|
| F050 | T056 | supported | A / break | 37/1323 | 2.80% |
| F095 | T098 | refuted | A / break | 37/1323 | 2.80% |
| F106 | T109 | undecided | A / adjacent-last | 51/1443 | 3.53% |
| F112 | T115 | refuted | A / adjacent-last | 51/1443 | 3.53% |
| F119 | T122 | refuted | A / break | 37/1323 | 2.80% |
| F123 | T126 | control-failed | A / page-adjacent | 41/1443 | 2.84% |
| F124 | T127 | refuted | A / page-adjacent | 41/1443 | 2.84% |
| F125 | T128 | undecided | A / page-break | 44/1443 | 3.05% |
| F138 | T140 | undecided | A / break | 37/1323 | 2.80% |
| F150 | T154 | refuted | A / tk-head | 2/98 | 2.04% |

Notes:
- F123 and F124 are the two T785 already found to reproduce only under the logged-era reader. The other eight are new candidates; F050 is the only supported one.
- 81 of the 112 findings have no T763 position unit, so their share is the corpus-wide token share (1.04%, under the bar). They are not flagged, but 3.09% of word types are new with letters: a finding that counts word types or vocabulary could shift more than its token share shows.
- Counting spelling, not membership, gives larger shares than T763's `counts.csv` for the same unit (F050 A/break: 37 here, 15 there). The flag here uses the spelling count the issue asks for. Under T763's membership count only F123 and F124 (page-adjacent, 29/1443) flag; the other eight do not.
- tier B findings rest on a task or T763 candidate script, not on the result file's own script; none flagged.
- 39 pre-fix findings reach no changed reader (they use `repeat_screen` or script-local readers that still discard braces).
- Static call graph: reach by name through imports and function bodies, so a script that imports a reader and never calls it counts as reaching it.
- Findings were not rerun; F123 and F124 aside, whether a flagged verdict changes is unknown.

Files: `plan.md`, `scripts.csv`, `prefix_findings.csv`, `finding_counts.csv`, `flagged.csv`, `units.csv`, `words.csv`.
Scripts: `scripts/t792_audit.py REPO results/t792` (exit 0), `scripts/t792_findings.py` (exit 0).
