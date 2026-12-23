# supported

T377 reproduces. All five replayed files are byte-identical to `results/t377/`, so every number in them matches. Every number in findings row F385 matches the replay. Full scope, both transcriptions, no subset.

## Numbers in F385

| Number | Logged | Replayed | Match |
|---|---|---|---|
| Paragraph-final tokens, ZL A+B | 559 | 559 | yes |
| `m` excess, ZL A+B (7.7 points) | +.077 | +0.077 | yes |
| `m` z, ZL / IT2a | 14.4 / 16.3 | 14.4 / 16.3 | yes |
| Line-end correlation r, z, ZL | +.89, 8.0 | +0.89, 8.0 | yes |
| Line-end correlation r, z, IT2a | +.90, 8.8 | +0.90, 8.8 | yes |
| `y` excess (z), ZL | +.177 (3.4) | +0.177 (3.4) | yes |
| Deficits `o`, `l`, `r`, ZL z range | -3.5 to -4.0 | -3.5, -3.9, -4.0 | yes |
| A `m` excess (z), ZL | +.085 (9.3) | +0.085 (9.3) | yes |
| B `m` excess (z), ZL | +.069 (10.8) | +0.069 (10.8) | yes |
| Undo B `m`->`r`, ZL: words, share | 39, 46% -> 77% | 39, 46% -> 77% | yes |
| Undo B `m`->`r`, IT2a share | 49% -> 79% | 49% -> 79% | yes |
| Other partners, B (ZL / IT2a) | 6-9% | 6% / 9% | yes |
| Undo A `m`->`n`, ZL: words, share | 25, 44% -> 36% | 25, 44% -> 36% | yes |
| A words, ZL / IT2a; best partner | 25-30; `n` | 25 / 30; `n` | yes |
| Latin plain: paragraph-end forms | none | none | yes |
| Planted `Z`: found alone, pairing with `s` | +.79 | `Z` only, +0.79 (ZL) | yes |
| Planted `Z` undo | 0% -> 78% | 0% -> 78% (ZL) | yes |
| A+B partner, ZL / IT2a | `n` / `r` | `n` / `r` | yes |

## Files

| File in `results/t377/` | Replay in `results/t1033/replay/` | `cmp` |
|---|---|---|
| `t377_ZL3b-n.md` | same name | identical |
| `t377_IT2a-n.md` | same name | identical |
| `zl.log` | same name | identical |
| `it.log` | same name | identical |
| `done.txt` | same name | identical |

## Commands

| Command | Exit |
|---|---:|
| `scripts/t1033_run.sh` | 0 |
| `t377_paragraph_end_forms.py`, ZL3b-n (inside the runner) | 0 |
| `t377_paragraph_end_forms.py`, IT2a-n (inside the runner) | 0 |
| `cmp results/t377/$f results/t1033/replay/$f`, five files | 0 |

The exact arguments are in `scripts/t1033_run.sh` and `plan.md`. The script ran unchanged with its own seed (377) and 500 draws. No patched copy or pool wrapper was needed. The run took about 25 minutes of wall time on a loaded machine. `scripts/t1033_time.py` is the timing step used for the plan.

## Notes

- No disagreement in any number.
- Several F385 figures are ZL only, though the row does not always say so. In IT2a the `m` excess is +.088 rather than +.077. The planted `Z` pairs with `s` at +.80 and undoes 0% -> 77%. The deficits are `l`, `r`, `o` at z -5.0, -4.3, -3.0.
- `scripts/t375_final_forms.py` changed after T377 was committed (da176f21). The identical output shows the change does not affect T377.
- A replay repeats the same code on the same data. It is not an independent recount.
