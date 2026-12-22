# T982: replay of T328

**Supported.** T328's five result files are byte-identical to the originals, and
every number from its runs in F337 matches. One number in F337's caveat, from a
smoke test whose command was not recorded, did not come back: see below.

## Commands

As in `plan.md`, full replay, one process at `nice -n 10`, seed 328, Python 3.14.7.
No old script was changed.

| Command | Exit |
|---|---:|
| `t328_gap_junction.py` on ZL3b-n | 0 |
| `t328_gap_junction.py` on IT2a-n | 0 |
| `t982_smoke50.py` on ZL3b-n (added after the plan) | 0 |

## Files

`cmp` against `results/`:

| File | Result |
|---|---|
| `t328.md` | identical |
| `t328.log` | identical |
| `t328_it2a.md` | identical |
| `t328_it2a.log` | identical |
| `t328_done.txt` | identical |

## Numbers

"Logged" covers both `results/t328*.md` and F337.

| Number | Logged | Replayed | Match |
|---|---|---|---|
| ZL gap pairs (A, B) | 732 (518, 214) | 732 (518, 214) | yes |
| ZL pages | 106 | 106 | yes |
| ZL reference pools, space / break | 9476 / 1348 | 9476 / 1348 | yes |
| ZL gap z | 1.31 | 1.31 | yes |
| ZL gap same-glyph O/E | 0.98 | 0.98 | yes |
| ZL space 5th pct / median | 6.57 / 9.10 (F337: 6.6 / 9.1) | 6.57 / 9.10 | yes |
| ZL space O/E | 0.54 | 0.54 | yes |
| ZL break median / 95th pct | 2.00 / 3.36 (F337: 2.0 / 3.4) | 2.00 / 3.36 | yes |
| ZL break O/E | 0.92 | 0.92 | yes |
| ZL control, verdict | pass, refuted | pass, refuted | yes |
| IT2a gap pairs (A, B) | 769 (556, 213) | 769 (556, 213) | yes |
| IT2a pages | 107 | 107 | yes |
| IT2a reference pools, space / break | 9521 / 1279 | 9521 / 1279 | yes |
| IT2a gap z | 1.18 | 1.18 | yes |
| IT2a gap same-glyph O/E | 0.93 | 0.93 | yes |
| IT2a space 5th pct / median | 6.09 / 8.68 (F337: 6.1 / 8.7) | 6.09 / 8.68 | yes |
| IT2a space O/E | 0.58 | 0.58 | yes |
| IT2a break median / 95th pct | 1.20 / 2.86 (F337: 1.2 / 2.9) | 1.20 / 2.86 | yes |
| IT2a break O/E | 0.87 | 0.87 | yes |
| IT2a control, verdict | pass, refuted | pass, refuted | yes |
| ZL gap z at 50 permutations (F337 caveat) | 1.67 | 1.17 | **no** |

## Disagreement

F337's caveat column (`findings.csv:338`), and T328's row in `tasks.csv:329`, say
a 50-permutation smoke test showed gap z 1.67. The committed script with only
`NPERM = 50`, on the same seed and ZL file, gives 1.17 (`smoke50.txt`). The
smoke test's command and code were not committed, so the cause is unknown; a
different script state or order of random draws would explain it. The number
decided nothing: T328's rule was applied to the 200-permutation run, and both
1.67 and 1.17 are below the line-break 95th percentile of 3.36. This verdict does
not count it as a decisive number.

## Limits

- A rerun on the same files and code shows the numbers reproduce. It does not
  test the loader or the null.
- The inputs are the research checkout's `voynich_20261028/data/` files
  (hashes in `plan.md`).
