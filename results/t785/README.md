# T785: rerun of the nine findings the rare-glyph loader shifted (#388)

Each producer script ran unedited, first through its own reader, then with whole `@ddd;` words kept. All logged numbers reproduce except F124, which reproduces only under the logged-era brace reader. No verdict label changes. Two calls change: F203's A reading (gap 1.7 to 3.3 points, over the 3-point bar) and F415's test 4 for ZL (Latin Bible control z 3.8, control-failed).

## Acceptance

| Item | Result |
|---|---|
| Logged numbers reproduced first | 8 of 9 producers byte-identical or table-identical; T127 only under the logged-era `vx.lines` (current one keeps brace letters) |
| Rare-glyph rerun of all nine | done; reader check matches T763 (A pages 11/114, B pages 4/82, AH paragraph-first 12/179) |
| Per-finding table | `tables.md` |
| Corrections | `rows.md`, `findings.csv` untouched |
| IT2a | identical in all six T386 scripts and in T413f |
| F123, F442 control cells | F123 unchanged. F442: A planted fade p .079 to .27, B unplanted Latin p .77 to .031, verdict control-failed unchanged |

## Gaps

- `dl/cantus/csv/chant.csv` absent: T123_126 ran with an empty file, T123's table excluded.
- `dl/bible/Vietnamese.xml` absent: T127 stops in its T129 section after the tables F124 needs.
- F415 test 4: the control fails on one Latin Bible draw. The Voynich rows are not printed when it fails. Post hoc, with the gate lifted (`scripts/t785_planet_posthoc.py`), the Voynich is unchanged: whole z -1.3, core 0.0.

## Files

- `plan.md`, `tables.md`, `rows.md`
- `unpatched/`, `rare/`, `unpatched-discard/`, `rare-discard/`: raw outputs, logs and `.done` files
- `posthoc/`: test 4 with the control gate lifted
- `heads_unpatched.json`, `heads_rare.json`: reader check
- Scripts: `scripts/t785_rerun.py`, `scripts/t785_run.sh`, `scripts/t785_heads.py`, `scripts/t785_planet_posthoc.py`
