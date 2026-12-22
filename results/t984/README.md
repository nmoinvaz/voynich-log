# T984: replay of T330

**Supported.** T330 reproduces exactly: `t330.md`, `t330.log` and `t330_done.txt` are byte-identical to the logged files, and every number in F339 matches.

## Command

Run from the worktree root, one process at `nice -n 10`, 1 hour cap. Exit 0.

    nice -n 10 uv run -q --no-project --python 3.14 --with numpy python -I -B scripts/t330_margin_word.py \
      ~/Source/voynich-research ~/Source/voynich-log/dl/bible "$PWD/work" ~/Source/voynich-log/dl results/t984/t330.md \
      > results/t984/t330.log

No old script was changed, copied or wrapped. The full run was replayed.

| Check | Exit |
|---|---:|
| Replay run | 0 |
| `cmp` of t330.md, t330.log, t330_done.txt against `results/` | 0 |

## results/t330.md

Cells with three numbers are count (or mean) / O/E / z.

| Row | Column | Logged | Replayed | Match |
|---|---|---|---|---|
| Voynich A | Pairs | 1323 | 1323 | yes |
| Voynich A | Same first glyph | 64 | 64 | yes |
| Voynich A | D | 3.125 / 0.972 / -0.8 | 3.125 / 0.972 / -0.8 | yes |
| Voynich A | W | 2 / 2.00 / 1.1 | 2 / 2.00 / 1.1 | yes |
| Voynich A | G | 62 / 0.37 / -9.6 | 62 / 0.37 / -9.6 | yes |
| Voynich A | S | 36 / 0.89 / -0.8 | 36 / 0.89 / -0.8 | yes |
| Voynich B | Pairs | 1988 | 1988 | yes |
| Voynich B | Same first glyph | 182 | 182 | yes |
| Voynich B | D | 3.165 / 0.928 / -2.3 | 3.165 / 0.928 / -2.3 | yes |
| Voynich B | W | 13 / 1.20 / 0.8 | 13 / 1.20 / 0.8 | yes |
| Voynich B | G | 169 / 0.63 / -7.3 | 169 / 0.63 / -7.3 | yes |
| Voynich B | S | 77 / 1.26 / 2.2 | 77 / 1.26 / 2.2 | yes |
| Voynich A+B | Pairs | 3311 | 3311 | yes |
| Voynich A+B | Same first glyph | 246 | 246 | yes |
| Voynich A+B | D | 3.154 / 0.940 / -2.3 | 3.154 / 0.940 / -2.3 | yes |
| Voynich A+B | W | 15 / 1.27 / 1.1 | 15 / 1.27 / 1.1 | yes |
| Voynich A+B | G | 231 / 0.53 / -11.5 | 231 / 0.53 / -11.5 | yes |
| Voynich A+B | S | 113 / 1.12 / 1.3 | 113 / 1.12 / 1.3 | yes |
| Plant: A+B, 50% (34 swaps) | Pairs | 3311 | 3311 | yes |
| Plant: A+B, 50% (34 swaps) | Same first glyph | 246 | 246 | yes |
| Plant: A+B, 50% (34 swaps) | D | 3.484 / 1.037 / 1.5 | 3.484 / 1.037 / 1.5 | yes |
| Plant: A+B, 50% (34 swaps) | W | 11 / 0.92 / -0.3 | 11 / 0.92 / -0.3 | yes |
| Plant: A+B, 50% (34 swaps) | G | 235 / 0.54 / -11.2 | 235 / 0.54 / -11.2 | yes |
| Plant: A+B, 50% (34 swaps) | S | 99 / 0.97 / -0.3 | 99 / 0.97 / -0.3 | yes |
| Plant: A+B, 100% (77 swaps) | Pairs | 3311 | 3311 | yes |
| Plant: A+B, 100% (77 swaps) | Same first glyph | 246 | 246 | yes |
| Plant: A+B, 100% (77 swaps) | D | 3.886 / 1.157 / 6.3 | 3.886 / 1.157 / 6.3 | yes |
| Plant: A+B, 100% (77 swaps) | W | 2 / 0.17 / -3.1 | 2 / 0.17 / -3.1 | yes |
| Plant: A+B, 100% (77 swaps) | G | 244 / 0.56 / -10.7 | 244 / 0.56 / -10.7 | yes |
| Plant: A+B, 100% (77 swaps) | S | 87 / 0.86 / -1.6 | 87 / 0.86 / -1.6 | yes |
| Negative: T331 A seed 7 | Pairs | 1485 | 1485 | yes |
| Negative: T331 A seed 7 | Same first glyph | 69 | 69 | yes |
| Negative: T331 A seed 7 | D | 3.377 / 0.962 / -1.2 | 3.377 / 0.962 / -1.2 | yes |
| Negative: T331 A seed 7 | W | 4 / 1.02 / 0.1 | 4 / 1.02 / 0.1 | yes |
| Negative: T331 A seed 7 | G | 65 / 0.40 / -9.0 | 65 / 0.40 / -9.0 | yes |
| Negative: T331 A seed 7 | S | 13 / 0.62 / -1.9 | 13 / 0.62 / -1.9 | yes |
| Negative: T331 A seed 8 | Pairs | 1490 | 1490 | yes |
| Negative: T331 A seed 8 | Same first glyph | 75 | 75 | yes |
| Negative: T331 A seed 8 | D | 3.840 / 1.001 / 0.0 | 3.840 / 1.001 / 0.0 | yes |
| Negative: T331 A seed 8 | W | 2 / 0.73 / -0.5 | 2 / 0.73 / -0.5 | yes |
| Negative: T331 A seed 8 | G | 73 / 0.44 / -8.2 | 73 / 0.44 / -8.2 | yes |
| Negative: T331 A seed 8 | S | 21 / 0.97 / -0.1 | 21 / 0.97 / -0.1 | yes |
| Negative: T331 A seed 9 | Pairs | 1470 | 1470 | yes |
| Negative: T331 A seed 9 | Same first glyph | 78 | 78 | yes |
| Negative: T331 A seed 9 | D | 3.705 / 1.026 / 0.8 | 3.705 / 1.026 / 0.8 | yes |
| Negative: T331 A seed 9 | W | 1 / 0.42 / -1.1 | 1 / 0.42 / -1.1 | yes |
| Negative: T331 A seed 9 | G | 77 / 0.49 / -7.6 | 77 / 0.49 / -7.6 | yes |
| Negative: T331 A seed 9 | S | 9 / 0.48 / -2.5 | 9 / 0.48 / -2.5 | yes |
| Negative: T331 B seed 7 | Pairs | 2120 | 2120 | yes |
| Negative: T331 B seed 7 | Same first glyph | 222 | 222 | yes |
| Negative: T331 B seed 7 | D | 3.739 / 1.019 / 0.8 | 3.739 / 1.019 / 0.8 | yes |
| Negative: T331 B seed 7 | W | 6 / 0.86 / -0.4 | 6 / 0.86 / -0.4 | yes |
| Negative: T331 B seed 7 | G | 216 / 0.85 / -2.7 | 216 / 0.85 / -2.7 | yes |
| Negative: T331 B seed 7 | S | 26 / 0.79 / -1.3 | 26 / 0.79 / -1.3 | yes |
| Negative: T331 B seed 8 | Pairs | 2120 | 2120 | yes |
| Negative: T331 B seed 8 | Same first glyph | 212 | 212 | yes |
| Negative: T331 B seed 8 | D | 3.689 / 1.014 / 0.6 | 3.689 / 1.014 / 0.6 | yes |
| Negative: T331 B seed 8 | W | 10 / 1.53 / 1.6 | 10 / 1.53 / 1.6 | yes |
| Negative: T331 B seed 8 | G | 202 / 0.78 / -4.1 | 202 / 0.78 / -4.1 | yes |
| Negative: T331 B seed 8 | S | 28 / 0.86 / -0.8 | 28 / 0.86 / -0.8 | yes |
| Negative: T331 B seed 9 | Pairs | 2108 | 2108 | yes |
| Negative: T331 B seed 9 | Same first glyph | 200 | 200 | yes |
| Negative: T331 B seed 9 | D | 3.560 / 0.989 / -0.4 | 3.560 / 0.989 / -0.4 | yes |
| Negative: T331 B seed 9 | W | 7 / 1.02 / 0.1 | 7 / 1.02 / 0.1 | yes |
| Negative: T331 B seed 9 | G | 193 / 0.77 / -4.4 | 193 / 0.77 / -4.4 | yes |
| Negative: T331 B seed 9 | S | 25 / 0.71 / -1.8 | 25 / 0.71 / -1.8 | yes |
| Positive control line | text | Positive control (full planted guard D z >= 3): pass (6.3). Detection limit: the 50% plant gives z 1.5. | Positive control (full planted guard D z >= 3): pass (6.3). Detection limit: the 50% plant gives z 1.5. | yes |
| Negative control line | text | Negative control (T331 glyph-rule texts with |D z| >= 3: at most 1 of 6): pass (0). | Negative control (T331 glyph-rule texts with |D z| >= 3: at most 1 of 6): pass (0). | yes |
| Verdict line | text | Verdict (A+B): refuted: given the same first glyph, openings are as alike as chance; no full look-alike guard (a weaker one is not excluded) | Verdict (A+B): refuted: given the same first glyph, openings are as alike as chance; no full look-alike guard (a weaker one is not excluded) | yes |

## findings.csv F339

Each F339 value is compared with the replayed file.

| Number | F339 | Replayed | Match |
|---|---|---|---|
| Pairs, A+B | 3311 | 3311 | yes |
| Same first glyph, A+B | 246 | 246 | yes |
| D mean, A+B | 3.154 | 3.154 | yes |
| D O/E, A+B | .940 | 0.940 | yes |
| D z, A+B | -2.3 | -2.3 | yes |
| D z, A | -0.8 | -0.8 | yes |
| D z, B | -2.3 | -2.3 | yes |
| W count | 15 | 15 | yes |
| W O/E | 1.27 | 1.27 | yes |
| W z | 1.1 | 1.1 | yes |
| G O/E, A+B | .53 | 0.53 | yes |
| G z, A+B | -11.5 | -11.5 | yes |
| G O/E, A | .37 | 0.37 | yes |
| G O/E, B | .63 | 0.63 | yes |
| S O/E, B | 1.26 | 1.26 | yes |
| S z, B | 2.2 | 2.2 | yes |
| Full plant D z | 6.3 | 6.3 | yes |
| 50% plant D z | 1.5 | 1.5 | yes |
| T331 negatives flagged | 0/6 | 0/6 | yes |

## Disagreements

None. No number differs, and the F339 text agrees with the replayed rows.

The inputs did not change: the imported scripts and the six `results/nulls/t331_*.json` files are as at 3fd796e, the commit T330 ran. The expected 11.5 identical openings in T330's task row came from a pre-run power check that this script does not produce; it was not compared.
