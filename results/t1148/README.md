# T1148: replay of T472 (F560)

**supported**

T472's control and report were rerun unchanged, in full. All 240 control rows, `control.log` and `t472.md` are
byte-identical to `results/t472/`. Every number in F560 reproduces.

## Compared numbers

| Number | Logged | Replayed | Match |
|---|---|---|---|
| `control.jsonl` rows equal | 240 | 240 | yes, same SHA-256 |
| `control.log` lines | 240 | 240 | yes, same SHA-256 |
| `t472.md` (all table cells and verdicts) | file | file | yes, same SHA-256 |
| True units, planted cells detected (z_L; z_G) | 24 of 24 | 24; 24 of 24 | yes |
| True units, false alarms | 0 | 0 | yes |
| Blind z_G, n 2 and 3, every level | 0% | 0% | yes |
| Blind z_G, layout B, every n | 0% | 0% | yes |
| Blind false alarms (z_L, page, original Naibbe) | 1 of 24 | 1 of 24 | yes |
| Blind false alarms, all other statistic and level pairs | 0 | 0 | yes |
| Amendment 2: blind z_L at the planted n, line restart | passes every n | 100% in every cell | yes |
| Amendment 2: blind z_G, n 6, line restart | 0 to 62% | 0% (B), 62.5% (A) | yes |
| Amendment 2: blind z_G, n 13, line restart | 100% in A only | 100% (A), 0% (B) | yes |
| Verdict | control-failed, Voynich not scored | same | yes |

`replay/compare.txt` is the output of `scripts/t1148_compare.py`.

## Commands

Run from the worktree root. `R=~/Source/voynich-research` (816e49d8), `DL=~/Source/voynich-log/dl`, `OUT` a new
scratch folder. Python 3.14.7, numpy 2.5.5, arm64 macOS.

| Command | Exit |
|---|---:|
| `gtimeout 3600 nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t472_cycle_tables.py $R $DL/bible $OUT/work $DL $OUT 1 control 2> $OUT/control.log` | 0 |
| same, phase `report`, stdout to `$OUT/report.stdout` | 0 |
| `python -I -B scripts/t1148_compare.py results/t472 $OUT results/t1148/replay` | 0 |

The control took 22.5 minutes with one worker. No old script was patched or wrapped. No solver was built or called.
`control.jsonl` is over 100 kB, so only its hash is committed (`replay/texts.sha256`).

## Not replayed

The tables in `results/t472/control_v1_failed.md` and `control_v2_segmentation.md` came from a diagnostic that was
never committed. No committed command reproduces them (declared in `plan.md`). No F560 number depends on them alone.

## Disagreements

None.
