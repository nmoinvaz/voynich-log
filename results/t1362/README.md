# T1362: recount of T186 and T193

**Verdict: supported.** All 58 checks match exactly and both calls follow under the reviewed code's conventions.

- T186: `-iin` is the top ending for the 625 `-m` words, 25.7% against 7.0%, +18.7. The rule passes.
- T193: the matched weighted difference is -1.8, under the 15-point bar.

## Blind first pass

The first pass was committed and pushed before any reviewed script was opened (`first_pass/recount.json`). It used the natural reading in `plan.md`.

| Value | Target | First pass |
|---|---:|---:|
| `-m` words | 625 | 624 |
| `-iin`, `-m` share | 25.7 | 25.7 |
| `-iin`, unmatched baseline | 7.0 | 6.8 |
| a-final, `-m` share | 33.6 | 33.9 |
| a-final, other share | 36.1 | 36.1 |
| weighted difference | -1.8 | -1.5 |

Both calls already followed.

## A porting error fixed after results were seen

The first run under the reviewed conventions failed one row: T193 a-final other share, 36.0 against 36.1 (`glyph_cap_run/`).

The cause was mine. `t193_200.py:25` takes `len(e)` of a joined string, so its cap of 6 counts EVA characters. I had counted 6 glyphs. `t184_192.py` takes `len(e)` of a glyph tuple, so its cap of 4 counts glyphs.

The fix changes only that reading. No tolerance or target changed. The glyph reading is kept as a row in `unstated.csv`.

## Unstated steps

Each row of `unstated.csv` undoes one convention and counts the rows that then fail. Both calls hold in every variant.

| Step the report and task rows leave unstated | Failing rows if read otherwise |
|---|---:|
| `cth ckh cph cfh ch sh` are one glyph each | 19 |
| "Mid-line" is every non-final word, the first included | 29 |
| Unreadable words are dropped before line position is set | 10 |
| T193 takes endings up to 6 characters; T186 up to 4 glyphs | 6 |
| T193's 6 counts EVA characters, not glyphs | 1 |
| T193 skips a group with under 20 endings on either side | 0 |

Also taken from the code: paragraph loci on pages matching `f\d+[rv]\d?`, `[a:b]` read as `a`, commas and `<->` as word breaks, ligature braces removed, and shares pooled over every `-m` word token.

The issue's hypothesis says "up to 4 glyphs". That holds for T186 only. With a cap of 4, T193's a-final shares are 35.2 and 37.7, its difference -2.5, its o-final shares 1.0 and 0.9, and the weighted difference -1.9.

## Text slips

- `results/t193_200.md:5-11`: the `-m` stem column sums to 624. The group ending in `g`, one stem, is dropped without a note (`scripts/t193_200.py:32`).
- `results/t193_200.md:1-13` and the T193 row of `tasks.csv`: no ending cap is stated, and the code's cap of 6 characters differs from T186's 4 glyphs.
- The T186 row of `tasks.csv`: "mid-line" words include each line's first word (`scripts/t184_192.py:52`, `scripts/t193_200.py:19`).

No printed number is wrong.

## What ran

One process, `nice -n 10 python3.14 -I -B`, standard library only. Data: `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt`.

| Command | Exit |
|---|---:|
| `scripts/t1362_recount.py results/t1362/first_pass` | 0 |
| `scripts/t1362_reviewed.py results/t1362` | 0 |
| second run of each, outputs compared with `cmp` | 0, identical |

No reviewed script was imported or run.
