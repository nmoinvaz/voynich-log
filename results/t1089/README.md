# T1089 · supported: T621 replays exactly

The unchanged `scripts/t621_forms.py` wrote a `t621.md` byte-identical to the committed one,
sha256 `ae3ac7b627be49fb892c9c4fcccf0ec7e176f02db135661cbfa1a119225ce108`. Full replay, no
subset. Every number in F691 and the old README matches. F691's "refuted" stands.

| Number (F691, old README) | Logged | Replayed | Match |
|---|---|---|---|
| `t621.md`, all tables | committed file | byte-identical | yes |
| m line-final / inner | 545 / 247 | 545 / 247 | yes |
| m line excess, z, gap z | +14.06 points, 34.85, 2.40 | +0.14064, 34.85, 2.40 | yes |
| @175; line-final count | 5 | 5 | yes |
| @175; line excess, z, gap z | +0.09 points, 2.68, -0.13 | +0.00085, 2.68, -0.13 | yes |
| ch line / inner | 674 / 8,838 | 674 / 8,838 | yes |
| ch line excess, z, gap z | +9.55 points, 4.56, 2.18 | +0.09547, 4.56, 2.18 | yes |
| planted finals z | 28.8 to 32.3 | 28.82, 32.29 | yes |
| planted plume z | 14.2 | 14.19 | yes |
| @243; eligible words | none | none | yes |
| shuffled candidates | below screen | below screen or absent | yes |
| plant removed | scoring stops | exit 1, "plant missed" | yes |

Statements the script does not print, read from the raw ZL3b-n lines:

| Statement | Raw lines | Match |
|---|---|---|
| five of the six words ending in @175; end a line | f76v.20, f86v3.30, f86v3.35, f111r.20, f111r.24; f112v.14 is inner | yes |
| only two follow a literal aii, both on f86v3, m also allowed | `cheokaii[@175;:m]`, `daiiraii[@175;:m]`; the rest end iii or ai | yes |
| the secondary @175; on f52r is not counted | f52r.7 `a[m:@175;]` | yes |
| all three @243; stand alone, two at line ends | f19r.5 and f20r.5 at line end, f49v.46 inner | yes |

## Commands

From the worktree root, one process at nice 10.

| Command | Exit | Time |
|---|---:|---:|
| main run, stdout to `replay/t621.md` | 0 | 3 min 33 s |
| `cmp results/t621/t621.md results/t1089/replay/t621.md` | 0 | |
| same with `--mutate=no-plant`, stdout to `replay/mutate.txt` | 1 (expected) | 3 min 2 s |

The full commands are in [plan.md](plan.md). `replay/mutate.err` holds the traceback, with
the worktree prefix removed from its paths. No script was patched and no wrapper was needed.

## Scope

The replay shows that the logged numbers follow from the committed code and the current
ZL3b-n file. It is not an independent check of the method. No disagreement with the text
was found.
