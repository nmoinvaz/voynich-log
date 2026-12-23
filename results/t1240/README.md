# T1240: replay of T812 (issue #843)

**supported.** The four gate files, the four log lines and tables.md are byte-identical to results/t812, and every decisive number in F899 matches.

Full replay, no subset, seed 812, 200 shuffle and 200 Euler bases, 20 plants. One process at nice -n 10 on the coordinator Mac, 849 s. No old script was changed and no decoding was done.

## Files that are not byte-identical

- `t812.svg`: one line, the footnote's host string (`Apple M5 Pro, 48 GB, macOS 27.2.1` in the original, `Apple M5, 32 GB, macOS 27.0.1` here). All drawn data is identical.

## Compared numbers

The full table (logged, replayed, match) is in `compare.md`. Summary:

| Group | Logged | Replayed | Match |
|---|---|---|---|
| Gates 1, 2, 3 per cell | ZL3b A FFF, IT2a A FFT, ZL3b B TFT, IT2a B TFF | same | yes |
| End plant D sign, ZL3b A / IT2a A | 4 / 3 of 20 | 4 / 3 | yes |
| End plant G above bar, 4 cells | 20 of 20 | 20 | yes |
| Reuse plant G at null, 4 cells | 0 of 20 | 0 | yes |
| Reuse plant D inside, ZL3b A, IT2a A, ZL3b B, IT2a B | 2, 0, 6, 11 | 2, 0, 6, 11 | yes |
| Pages with 9+ P lines, A / B | 99 / 78 | 99 / 78 | yes |
| A tokens, ZL3b / IT2a | 6,559 / 6,655 | 6,559 / 6,655 | yes |
| A tokens with a far set, ZL3b / IT2a | 2,705 / 2,764 | 2,705 / 2,764 | yes |
| Euler D mean range | .139 to .156 | .139 to .156 | yes |
| Pilot observed D, A / B (not decisive) | .084 / .154 | .084 / .154 | yes |
| Pilot full D_all, A / B (not decisive) | .156 / .123 | .156 / .123 | yes |
| Pilot shuffle 5th-95th, A / B (not decisive) | .151-.265 / .183-.226 | same | yes |
| Pilot matched D_all, A / B (not decisive) | .182 / .144 | .131 / .152 | no |
| Pilot Euler D range, A / B (not decisive) | .081-.168 / .142-.176 | .049-.193 / .139-.156 | no |

The pilot's script was not committed. Matched D_all and the Euler redraws depend on the order of random draws, which my recomputation cannot know, so these two rows do not test the pilot.
The paired-plant values (dG -.18 and -.11) were not replayed for the same reason.

## Text problems in results/t812/README.md

1. Line 27 says the raw sign test "passes in A (20 of 20 and 13 to 15 of 20)". The open plant's 13 (ZL3b) and 15 (IT2a) are both below the 16 of 20 the gates require.
   The counts themselves match `gate_*_A_base.json`.
2. Line 36 says "each poured page holds about 66 tokens". 66 is ZL3b A's manuscript pages (6,559 / 99). The poured Latin pages hold about 105 words and 73 to 81 tokens of 4+ letters,
   31 to 37 of them with a far set (`replay/poured.txt`).

Neither changes a gate or F899. No rounding difference was found between F899 and the result files.

## Commands

From the worktree root:

| Command | Exit |
|---|---|
| `scripts/t1240_run.sh`: `t812_far.py ... gate` for ZL3b A, ZL3b B, IT2a A, IT2a B | 0, 0, 0, 0 |
| same script: `t1240_extra.py` (seed 8120, 20 bases; counts and pilot values) | 0 |
| same script: `t1240_t812_report.py` | 0 |
| `scripts/t1240_poured.py > results/t1240/replay/poured.txt` | 0 |
| `scripts/t1240_compare.py` | 0 |

Python through `uv run -q --no-project --with numpy python -I -B`.

`t1240_t812_report.py` is `t812_report.py` with its output folder changed from `results/t812` to `results/t1240/replay`.
