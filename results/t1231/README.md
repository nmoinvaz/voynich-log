# T1231 replay of T798

**supported.** All five CSVs from the replay are byte-identical to `results/t798/`. All 178 values
compared in the old README and F892 match, with no differences and no text slips
([table](compare.md)).

The replay was full, with no subset, on the current cached ZL3b and IT2a, whose checksums
`t783_comments.sources` verified. It took under a minute of one process.

## Commands

From the repository root, with `DL=~/Source/voynich-log/dl` and
`py="nice -n 10 uv run -q --no-project --with numpy python -I -B"`. numpy is needed only because
`t783_comments` imports `t781_stars`. The first try without it stopped at that import.

| Command | Exit | Result |
|---|---:|---|
| `$py scripts/t798_controls.py $DL` | 0 | synthetic checks pass, 51 moves |
| `$py scripts/t798_controls.py $DL switch` | 1 | expected: switched left boundary |
| `$py scripts/t798_controls.py $DL glyph` | 1 | expected: changed stream |
| `$py scripts/t798_controls.py $DL drop` | 1 | expected: T793 exact set |
| `$py scripts/t1231_replay.py $DL` | 0 | five CSVs in `replay/` |
| `$py scripts/t1231_replay.py $DL pair` | 1 | expected: paired pages |
| `python3 -I -B scripts/t1231_check.py` | 0 | 39 rows, 178 values, 0 differ; 5 files identical |

The old scripts are unchanged. `scripts/t1231_replay.py` imports `t798_spans.py` and redirects
only its CSV writer, so `results/t798/` was not written. Logs are in `replay/`.

## Scope

`results/t798/controls.md` and `README.md` are written by hand, so they have no replayed copy.
Their three control failures and the `pair` failure recur. The commit order plan (6763986a),
controls (d326358c), comparison (94381967) is as F892 states. The old README's two statements about
earlier reruns are history and were not repeated.

The replay reuses the old code and T793's committed files. It checks that the numbers reproduce,
not that the method is independently right.
