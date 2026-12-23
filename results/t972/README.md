# T972: replay of T414

**Supported.** T414's committed scripts, run unchanged on the current data, reproduce every replayed output exactly, and every number in F462 and F463. Four numbers in the prose of `results/t414/SUMMARY.md` are off by .001 to .01 from T414's own stored outputs. None decides a verdict or appears in F462 or F463.

## Files

- 29 files byte-identical: all 24 `raw/*.json`, `bh.json`, `t219_seeds.md`, `part1_it2a.md`, `part2_within_page.md`, `part4_bh.md`.
- All 36 `boot/*.json`: estimate, every leave-one-quire-out value and every draw run are identical. Intervals are identical where all draws were run.
- `part3_intervals.md`: 55 of 90 table rows identical. The other rows belong to cells run with fewer draws (see `plan.md`).

Per file: `files.md`.

## Numbers

`numbers.md` lists each compared number (where, logged, replayed, match): 219 match, 4 differ, 34 not replayed.

### The four that differ

The replayed values equal T414's stored ones, so the cause is in the text of `SUMMARY.md`, apparently rounding or copying by hand.

| SUMMARY.md | Number | Text says | Data | Source of the data (same in `results/t414/`) |
|---|---|---:|---:|---|
| line 19 | ZL within-page T219, B both-off minus first-off | .65 | .6438 (.64) | `raw/p12_ZL_page_T219.json`; `part2_within_page.md:10` |
| line 23 | ZL B end to rest, jackknife upper end | .033 | .03250 (.032) | `boot/boot_item3_ZL_B.json` (LOQO) |
| line 23 | IT2a A end to first glyph given rest, bits | .013 | .01353 (.014) | `boot/boot_item3_IT2a_A.json`; `part3_intervals.md:39` |
| line 26 | planted line key excess, lower end of the range | .025 | .02447 (.024) | `raw/p1_ZL_item5.json` |

The .64 is still above the .30 bar.

### Not replayed

- Bootstrap intervals of items 6 and 8 (both readings), items 2, 4, 9 and 10 on IT2a, and the failed word bootstrap of item 1 ZL A. These ran 20 draws, identical to the first 20 stored draws. This was the subset declared in `plan.md` before any run.
- Numbers `SUMMARY.md` quotes from earlier tasks and T414's scripts do not compute (for example z 33.3 / 102.2, planted key 39.3, best language end lock .58).

## Commands

`scripts/t972_run.sh` (arguments in `replay/logs/exit.txt`), then `scripts/t972_compare.py <repo root>`. Python through `uv run --with numpy python -I -B`, nice 10, one process. No old script was changed or patched.

| Step | Script | Exit | Seconds |
|---|---|---:|---:|
| p12 | t414_p12.py | 0 | 265 |
| p1b | t414_p1b.py | 0 | 347 |
| word1 | t414_boot.py | 0 | 133 |
| word2 | t414_boot.py | 0 | 50 |
| word3 | t414_boot.py | 0 | 269 |
| glyZL | t414_boot.py | 0 | 332 |
| glyIT | t414_boot.py | 0 | 53 |
| seeds | t414_t219_seeds.py | 0 | 67 |
| bh | t414_bh.py | 0 | 192 |
| gly68 | t414_boot.py | 0 | 414 |
| report | t414_report.py | 0 | 0 |
| compare | t972_compare.py | 0 | |
