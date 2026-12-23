supported

# T1014: replay of T635 (#617)

T635 reproduces. Its committed scripts, run unchanged with their own seed (586)
and 2,000 shuffles, gave both stored reports byte for byte, twice. Every number
in F710 follows from the replayed tables. Full scope, no subset. No path patch or
worker wrapper.

## Outputs

| Stored file | Replay | sha256 | Byte-identical |
|---|---|---|---|
| `results/t635/t635.md` | `replay/t635.md`, `.run2.md` | `d57e8ebe...` | yes, both runs |
| `results/t635/boundaries.md` | `replay/boundaries.md`, `.run2.md` | `74150ad9...` | yes, both runs |

## Numbers in F710 and the T635 README

O/E is observed over expected.

| Number | Logged | Replayed | Match |
|---|---:|---:|---|
| IT2a unequal-initial MI z, A | 8.2 (8.15) | +8.148 | yes |
| IT2a unequal-initial MI z, B | 11.8 (11.81) | +11.813 | yes |
| ZL unequal-initial MI z, A | 7.46 | +7.458 | yes |
| ZL unequal-initial MI z, B | 12.22 | +12.220 | yes |
| ZL gallows O/E within paragraphs, A | .446 | 0.446 | yes |
| ZL gallows O/E within paragraphs, B | 1.070 | 1.070 | yes |
| IT2a gallows O/E within paragraphs, A | .495 (.50) | 0.495 | yes |
| IT2a gallows O/E within paragraphs, B | 1.063 (1.06) | 1.063 | yes |
| Directed pairs above 1.3, ZL A, B | 10/10, 10/10 | 10, 10 | yes |
| Directed pairs above 1.3, IT2a A, B | 10/10, 10/10 | 10, 10 | yes |
| ZL B across breaks, observed / expected | 31 / 101.5 | 31 / 101.504 | yes |
| ZL B within paragraphs, observed / expected | 52 / 48.6 | 52 / 48.604 | yes |
| ZL A across breaks, observed / expected | 5 / 26.9 | 5 / 26.937 | yes |
| ZL A within paragraphs, observed / expected | 10 / 22.44 | 10 / 22.440 | yes |
| Verdict line | Partial | Partial | yes |

The 40 directed-pair rows and the six boundary rows are covered by the byte
comparison.

## Controls

| Control | Logged | Replayed | Match |
|---|---|---|---|
| T586's ZL values through the same code path | reproduced | check passed, exit 0 | yes |
| Analytic counts against enumeration | match | check passed, exit 0 | yes |
| `--mutate=self` | fails | `short-page enumeration mismatch`, exit 1 | yes |
| `--mutate=position` | fails | `ZL boundary subtraction disagrees with enumeration`, exit 1 | yes |

## Commands

From the worktree root, at `nice -n 10`, one process, time cap 600 s. Python is
`uv run -q --no-project --with numpy python -I -B`. ARGS is
`~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl`.

| Command | Output in `replay/` | Exit |
|---|---|---:|
| `scripts/t635_adjacent.py ARGS` (twice) | `t635.md`, `t635.run2.md` | 0, 0 |
| `scripts/t635_boundaries.py ARGS` (twice) | `boundaries.md`, `boundaries.run2.md` | 0, 0 |
| `scripts/t635_adjacent.py ARGS --mutate=self` | `mutate_self.txt` | 1 |
| `scripts/t635_boundaries.py ARGS --mutate=position` | `mutate_position.txt` | 1 |

Exit codes are in `replay/exit.txt`. Home paths in the two traceback files are
written as `~`.

Inputs: research checkout 816e49d8, `ZL3b-n.txt` sha256 `bf5b6d4a...`,
`IT2a-n.txt` `7f27a8b0...`.

## Disagreements

None between the replay and the stored text or F710.

## Not covered

T586's own run was not repeated. T635 reads its stored
`results/t586/t586_{A,B}.json` and checks ZL against them. The replay shows that
the logged numbers follow from the code and data, not that the method is right.
