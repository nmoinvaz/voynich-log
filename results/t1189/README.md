supported

# T1189: replay of T797

`scripts/t797_source.py`, run unchanged, gives `source.json` byte-identical to `results/t797/source.json`.
Every decisive number in F890 and in T797's README and rows.md reproduces. Full replay, no subset, no seed.

## Commands

Run from the worktree. Plan committed first (b64f8fe5). `D=~/Source/voynich-log/dl`.

| Command (all `nice -n 10 uv run -q --no-project --with numpy python -I -B`) | Output | Exit |
|---|---|---|
| `scripts/t797_source.py . $D/bible scripts $D results/t1189/replay` | `replay/source.json`, `replay/stdout.log` | 0 |
| `cmp results/t797/source.json results/t1189/replay/source.json` (plain shell) | identical | 0 |
| `scripts/t1189_check.py . $D/bible scripts $D results/t1189/replay` | `replay/check.json`, `replay/check.log` | 0 |

`t1189_check.py` is new and was corrected twice while being written. The first run stopped because it gave T772 the
worktree as REPO instead of the research checkout. The second counted all T778 units, not only restarts, and missed
T772's input file. The T797 script was not touched.

## Numbers

| Number | Logged | Replayed | Match |
|---|---|---|---|
| Paragraph lines | 4023 | 4023 | yes |
| Lines with a first gap (loader) | 626 | 626 | yes |
| Lines with a first gap (T793 alignment) | 636 | 636 | yes |
| Same first-gap index | 4005 | 4005 | yes |
| Index differs by one | 18 | 18 | yes |
| Gap on one side only (loader, alignment) | 0, 0 | 0, 0 | yes |
| T793 lines outside paragraph lines | 10 | 10 | yes |
| T721 and T724 units, ZL3b / IT2a | 452 / 465 | 452 / 465 | yes |
| T772 units, ZL3b / IT2a | 569 / 572 | 569 / 572 | yes |
| T778 units, ZL3b / IT2a | 181 / 190 | 181 / 190 | yes |
| T721 pairs: common, ZL only, IT2a only | 419, 33, 46 | 419, 33, 46 | yes |
| Of 419: same word indexes, same words | 253, 318 | 253, 318 | yes |
| F811 IT2a O/E (rows.md) | 1.47 | 1.4747 (logged score file) | yes |
| F870 IT2a D (rows.md) | +.732 | +.7322 (logged score file) | yes |
| T793 changed pairs under IT2a | 149 of 452 (33%) | 149 of 452 (T793's table, not recounted) | yes |

The T772 and T778 unit counts in `source.json` are read from the producers' gate files. `check.json` also rebuilds the
four IT2a counts from the producers' own unit builders: 465, 465, 572, 190.

The F811 and F870 values are read from T721's and T778's committed score files. No score was rerun, as in T797.

## The code claims

- While building IT2a units, T721, T724 and T778 open only `dl/ivtff/IT2a-n.txt`.
- T772 opens only `voynich_20261028/data/IT2a-n.txt` in the research checkout. It is byte-identical to the dl file.
- All 18 one-word differences are T793's index one above the loader's, each on a line with a `?` before the gap.
- `t721_post.py` line 141 calls `lines()` on each reading's own file, as F890's check note says.

## Disagreements

None. No rounding slip was found between F890 and T797's files.
