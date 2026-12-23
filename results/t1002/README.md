# T1002: replay of T619

**Supported.** Every number in results/t619 and in findings row F689 reproduces.
`replay/t619.md` is byte-identical to `results/t619/t619.md`, so every value in that table
matches to the printed digit.

## Compared numbers

Gaps are in percentage points. ZL is ZL3b.

| Number (source) | Logged | Replayed | Match |
|---|---|---|---|
| ZL frame gap, z (F689, t619.md) | +11.5, 12.4 | +11.496, 12.37 | yes |
| ZL frame + section (F689) | +11.4, 11.8 | +11.351, 11.81 | yes |
| ZL frame + section + q (F689) | +8.2, 8.2 | +8.192, 8.23 | yes |
| ZL frame + page + q (F689) | +8.3, 3.8 | +8.264, 3.79 | yes |
| IT2a frame + section + q (F689) | +8.0, 7.9 | +7.969, 7.90 | yes |
| IT2a frame + page + q (F689) | +6.7, 3.3 | +6.652, 3.25 | yes |
| ZL q-matched mixed slots (F689) | 5,623 | 5623 | yes |
| ZL within-page mixed slots (F689) | 1,218 | 1218 | yes |
| Controls of 20, ZL pair, register, shuffled (t619.md) | 20, 19, 20 | 20, 19, 20 | yes |
| Controls of 20, IT2a (t619.md) | 20, 20, 20 | 20, 20, 20 | yes |
| Control range (F689) | 19-20 of 20 | 19-20 | yes |
| Gap after matching (t619 README) | about 8 | +8.192, +7.969 | yes |
| Pair detections with `--mutate=drop-pair`, both readings (t619 README) | 0 of 20, nonzero exit | 0, 0, exit 1 | yes |
| T383d2 reproduction within .001 of .115, .112 (plan.md) | passes | .11496, .11235 | yes |
| Whole table (t619.md) | file | byte-identical | yes |

## Commands

See [plan.md](plan.md), committed at c8e43a39 before the runs. Python ran through
`uv run --with numpy` with `-I -B` at nice 10, one process.

| Command | Output | Exit |
|---|---|---:|
| `scripts/t619_plume.py $A` | replay/t619.md | 0 |
| `scripts/t619_plume.py $A --mutate=drop-pair` | replay/mutate.md, replay/mutate.err | 1, as expected |
| `cmp replay/t619.md ../t619/t619.md` | | 0 |

No script was changed or patched. Data: research checkout at 816e49d8.

| Input | SHA-256 (first 16) |
|---|---|
| ZL3b-n.txt | bf5b6d4ac1e3a51b |
| IT2a-n.txt | 7f27a8b0feed8f6d |

## Disagreements

None in the numbers.
