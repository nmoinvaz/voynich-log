# T1205: replay of T654

**Supported.** T654's committed scripts, run unchanged, give a `tables.md` byte-identical to
`results/t654/tables.md` (SHA-256 `0089d3fd...3e555`), and every number in the F734 row reproduces.

[Plan](plan.md) · [Replayed tables](replay/tables.md)

## Compared numbers

`cmp` covers every number in `tables.md` (controls, coverage, the nine gap rows, the six
unanimous-opening shares). The rows below are the numbers quoted in F734 and `results/t654/README.md`.

| Source | Number | Logged | Replayed | Match |
|---|---|---|---|---|
| F734 | first-glyph agreement, excluded lines | 98.32%, 1,873 of 1,905 | 98.320%, 1873/1905 | yes |
| F734 | last-word initial agreement | 77.48% | 77.480% (1476/1905) | yes |
| F734 | first-minus-last gap | +20.84 | +20.840 | yes |
| F734 | 95% interval | +18.72 to +23.03 | +18.716 to +23.029 | yes |
| F734 | verdict by rule | undecided | undecided | yes |
| README | A: lines, first, last | 633, 98.10%, 74.25% | 633, 98.104%, 74.250% | yes |
| README | A: gap, interval | +23.855, +20.185 to +27.565 | +23.855, +20.185 to +27.565 | yes |
| README | B: lines, first, last | 1,272, 98.43%, 79.09% | 1272, 98.428%, 79.088% | yes |
| README | B: gap, interval | +19.340, +16.781 to +21.973 | +19.340, +16.781 to +21.973 | yes |
| README | Pooled: lines, first, last | 1,905, 98.32%, 77.48% | 1905, 98.320%, 77.480% | yes |
| README | Pooled: gap, interval | +20.840, +18.716 to +23.029 | +20.840, +18.716 to +23.029 | yes |
| README | readable opening in all three | 3,902 of 4,024 (96.97%) | 3902 of 4024 (96.968%) | yes |
| README | lines outside T653, used | 1,905 of 2,148 | 1905 of 2148 | yes |
| README | excluded lines with a single-word reading | 20 | 20 | yes |
| README | unequal, two or more words: gap | +20.96 | +20.955 (exact 20.9549) | number reproduces; README rounding slip |
| README | included lines, readable ends | 1,782, +0.90 | 1782, +0.898 | yes |
| README | later-line shares on unanimous openings | 6 reproduce T653, within 20% of T632 | 6 of 6 yes | yes |
| README | self agreement | perfect | 3912/3912 at both ends | yes |
| README | line-first and all-word controls | passed every trial | 20/20 and 20/20 | yes |
| README | fresh process | identical tables | two runs byte-identical | yes |
| README | four deliberate failures (left, self, plant, sign) | fail | all exit 1 at the matching check | yes |

## Text slip

`results/t654/README.md:29` gives the unequal-count gap as +20.96 points.
`results/t654/tables.md:35` gives +20.955. The exact value is 100 * (1854 - 1459) / 1885 = 20.9549,
which rounds to +20.95. It looks like a second rounding of +20.955. It is not in F734 and
changes no verdict.

## Files

`replay/tables.md` and `replay/tables_run2.md` are byte-identical to the original. No replayed file
with an original differs. The `replay/mutate_*` files have no original. In their `.err` files the
home directory was rewritten to `~`.

## Commands and exit codes

    py() { gtimeout 1800 nice -n 10 uv run -q --no-project --with numpy python -I -B "$@"; }
    A=(scripts/t654_endpoints.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl)

| Command | Exit |
|---|---|
| `py $A > results/t1205/replay/tables.md` | 0 |
| `py $A > results/t1205/replay/tables_run2.md` | 0 |
| `py $A --mutate=left` | 1 (right alignment fixture failed) |
| `py $A --mutate=self` | 1 (self alignment failed) |
| `py $A --mutate=plant` | 1 (endpoint controls failed, opening 0/20) |
| `py $A --mutate=sign` | 1 (included control failed) |

All six runs took about 8 s together. No subset, solver, wrapper or patched script.

## Limits

This is a rerun of the same code on the same transcriptions. It shows the numbers reproduce,
not that the method is right.
