# T1188: does T791 reproduce on a replay of its own scripts?

**Supported.** Every replayed number in `results/t791` and F889 reproduces. `gate.json`, `score.json`,
`t791.md`, `linec.txt` and the first gate's `gate.json` are byte-identical. `t791.svg` differs only in
the host named in its footnote.

Full replay, no subset. See [plan.md](plan.md).

## Compared numbers

| Number | Logged | Replayed | Match |
|---|---|---|---|
| Words by shape `2`, `3`, `5`, rare | 2,956 / 459 / 349 / 237 | 2,956 / 459 / 349 / 237 | yes |
| `ch` words | 8,748 | 8,748 | yes |
| Informative words A, B, C | 2,439 / 2,389 / 1,378 | 2,439 / 2,389 / 1,378 | yes |
| Control, `sh` against `ch` | +10.5, p .0001 | +10.5 (10.535), p .0001 | yes |
| Gaps by shape (points) | +9.9 / +13.4 / +13.5 / +6.9 | 9.907 / 13.419 / 13.538 / 6.851 | yes |
| Statistic A, B, C | 3.728 / 3.951 / 5.983 | 3.728 / 3.951 / 5.983 | yes |
| p A, B, C | .295 / .277 / .114 | .29457 / .27667 / .11419 | yes |
| Gate, +8 plant: A and B, B, all three | 171 / 184 / 127 | 171 / 184 / 127 | yes |
| Gate, no plant (A and B) | 4 | 4 | yes |
| Gate, independent word, page, line (A and B) | 5 / 3 / 3 | 5 / 3 / 3 | yes |
| Gate, tied word, page, line (all three) | 7 / 2 / 7 | 7 / 2 / 7 | yes |
| First gate, +8 plant: A, B, both | 175 / 184 / 167 | 175 / 184 / 167 | yes |
| First gate, none and independent (both) | 5 / 7 / 4 / 3 | 5 / 7 / 4 / 3 | yes |
| First gate, tied word, page, line (both) | 8 / 11 / 200 | 8 / 11 / 200 | yes |
| `linec`, +8 plant: C, A and B, all three | 652 / 875 / 617 of 1,000 | 652 / 875 / 617 | yes |
| `linec`, tied line: C | 16 of 200 | 16 | yes |
| Fixture statistics | 210.0, p .0001; 0.0, p 1 | 210.0, p .0001; 0.0, p 1 | yes |
| Verdict | refuted | refuted | yes |

## Files

| File | Against | Result |
|---|---|---|
| `replay/gate.json` | `results/t791/gate.json` | identical |
| `replay/score.json` | `results/t791/score.json` | identical |
| `replay/t791.md` | `results/t791/t791.md` | identical |
| `replay/linec.txt` | `results/t791/linec.txt` | identical |
| `replay/first_gate/gate.json` | `results/t791/gate.json` at 44d2c835 | identical |
| `replay/t791.svg` | `results/t791/t791.svg` | line 32 only: `Apple M5, 32 GB, macOS 27.0.1` for `Apple M5 Pro, 48 GB, macOS 27.2.1` |

## Commands

`scripts/t1188_run.sh` ran all of these; each exited 0 (`replay/exits.txt`).

| Step | Script | Exit |
|---|---|---:|
| fixture, gate, score, report | `t791_run.sh` (unchanged) | 0 |
| graph | `t1188_t791_graph.py` | 0 |
| line stratification | `t791_linec.py` (unchanged) | 0 |
| first gate | `t1188_t791_shapes_44d2.py` | 0 |

Copies used:

- `scripts/t1188_t791_graph.py`: `t791_graph.py` with the folder `results/t791` changed to
  `results/t1188/replay`.
- `scripts/t1188_t791_shapes_44d2.py`: `t791_shapes.py` as committed at 44d2c835, unedited.

## Not replayed, and wording

- "+8 on shape `3` alone found in 49% to 64% of runs" (README limits, F889) has no committed script.
- STRUCTURE.md line 507 says `q` follows "each of v101's six `sh` shapes alike". `%`, `+` and `!` were
  tested only as one pooled class. F889's limits and the T791 README bound the result correctly.
- No rounding slip found between F889 and T791's files.
