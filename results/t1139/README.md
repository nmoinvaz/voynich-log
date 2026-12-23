supported

# T1139 · Replay of T722

The four output files are byte-identical to T722's, so every number in the
replayed scope reproduces. The replay was full ([plan](plan.md)). One number in
F813's text is rounded wrongly: shifts alone is +0.015468, which is +.015 and not
+.016. The decision does not depend on it.

## Files

| File | `results/t722/` against `replay/` | sha256, both sides (first 16) |
|---|---|---|
| control.md | identical | 8db2709f9dcb54dc |
| tables.md | identical | e714b7f6a48bd3ca |
| complex.md | identical | de23b6d0073bf1fc |
| t722.svg | identical | b2e599dfb2371431 |

## Numbers

Logged values are from T722's README and F813. Replayed values are from
`replay/`.

| Quantity | Logged | Replayed | Match |
|---|---|---|---|
| B none | +0.0169 (+0.0084 to +0.0282); F813 +.017 | +0.016892 (+0.008355 to +0.028173) | yes |
| B merges only | +0.0144 (+0.0071 to +0.0239); F813 +.014 | +0.014407 (+0.007075 to +0.023929) | yes |
| B shifts only | +0.0155 (+0.0071 to +0.0266) | +0.015468 (+0.007129 to +0.026605) | yes |
| B shifts only, F813 | +.016 | +0.015468 | no, text rounding |
| B complex only | +0.0030 (−0.0012 to +0.0097); F813 +.003 (−.001 to +.010) | +0.003020 (−0.001171 to +0.009707) | yes |
| B complex change | −0.0139 (−0.0238 to −0.0056); F813 −.014 (−.024 to −.006) | −0.013873 (−0.023758 to −0.005618) | yes |
| A none | −0.0072 (−0.0357 to +0.0281) | −0.007245 (−0.035694 to +0.028054) | yes |
| A merges only | +0.0044 (−0.0078 to +0.0177) | +0.004446 (−0.007834 to +0.017737) | yes |
| A shifts only | −0.0073 (−0.0357 to +0.0280) | −0.007263 (−0.035681 to +0.028031) | yes |
| A complex only | −0.0155 (−0.0414 to +0.0191) | −0.015519 (−0.041383 to +0.019134) | yes |
| All cuts restored, B and A | 0 exactly | 0, 0 nonzero of 2,000 draws each | yes |
| B merges: events, lines, pages | 61, 59, 36 | 61, 59, 36 | yes |
| B shifts: events, lines, pages | 2, 2, 2 | 2, 2, 2 | yes |
| B complex: events, lines, pages | 68, 64, 27 | 68, 64, 27 | yes |
| A merges: events, lines, pages | 102, 100, 60 | 102, 100, 60 | yes |
| A shifts: events, lines, pages | 1, 1, 1 | 1, 1, 1 | yes |
| A complex: events, lines, pages | 19, 19, 17 | 19, 19, 17 | yes |
| 1 ZL word to 3 GC, B and A | 65, 10 | 65, 10 | yes |
| 1 to 4, B and A | 2, 1 | 2, 1 | yes |
| 3 to 1, B and A | 1, 8 | 1, 8 | yes |
| Decision in B | complex | complex | yes |

The T714 identical-glyph estimates and the single f34r.5 drawing gap are
asserted by the script, which passed. The glyph positions that T722's plan quotes
for that gap (21, 23, 28, 29) were not checked separately.

## Commands and exit codes

Commands are in [plan.md](plan.md). Run once each, in order.

| Command | Exit |
|---|---|
| `--control` | 0 |
| tables (no option) | 0 |
| `--describe` | 0 |
| `--mutate=gap` | 1, unexpected drawing gap |
| `--mutate=edge` | 1, zero endpoint excluded |
| `--mutate=draw` | 1, nonzero control draw |
| `--mutate=glyph` | 1, different glyphs |
| `--mutate=omit` | 1, wrong single-class restoration |
| `--mutate=missed` | 1, missed split accepted |
| `scripts/t1139_t722_graph.py` | 0 |

The whole run took under 3 minutes. `scripts/t1139_t722_graph.py` differs from
`t722_graph.py` only in the folder it reads and writes.
