# T483: record repairs

Work in progress. The full defect table comes with `corrections.csv`.

## Files

| File | What it is | Printed by |
|---|---|---|
| `plan.md` | what counts as a defect, fixed before the sample was drawn | |
| `hash_seed.md` | drift trait under 10 hash seeds, and two fixes | `scripts/t483_hash_seed.py` |
| `rerun/sukhotin.md` | F016, rerun 2026-12-22 | `scripts/sukhotin.py` |
| `rerun/frame_strip.md` | F020, rerun | `scripts/frame_strip.py` |
| `rerun/neume_test.md` | F021, rerun | `scripts/neume_test.py` |
| `rerun/chord_order.md` | F024, rerun | `scripts/chord_order.py` |
| `rerun/two_hymns.md` | F035, rerun | `scripts/two_hymns.py` |
| `rerun/survivor.md` | F036, rerun | `scripts/survivor.py` |
| `rerun/cycles.md` | F037, rerun | `scripts/cycles.py` |
| `rerun/water_test.md` | F039, rerun | `scripts/water_test.py --placebo` |
| `rerun/t013.md`, `t023.md`, `t041.md` | F013, F023, F041, recomputed | `scripts/t483_early_inline.py` |
| `rerun/t002_stage1.md` | F002, rank of the true parsing in stage 1, from `scripts/stage1.json` | `scripts/t483_early_inline.py` |
| `recovered/f002_wordsum.txt` | F002, word-sum control on Greek: greedy search, then annealing | `scripts/wordsum.py` functions |
| `recovered/f014.txt` | F014 | `scripts/classical.py`, `scripts/variants.py` |
| `recovered/f015.txt` | F015 | `scripts/guido_songs.py`; the table by an inline check on its melodies |
| `recovered/f018.txt` | F018 | `scripts/roles.py` |
| `recovered/f022.txt` | F022 | `scripts/group_songs.py` |
| `recovered/f025_f026.txt` | F025 above the `----`, F026 below | `scripts/tab_chords.py`, `scripts/b_control.py` |
| `recovered/f027.txt` | F027 | `scripts/music_feel.py` |
| `recovered/f029.txt` | F029, control run, then test run | `scripts/chant_key.py` |
| `recovered/f030.txt` | F030 | `scripts/sing_key.py` |
| `recovered/f031.txt` | F031 | `scripts/sing_b.py` |
| `recovered/f034.txt` | F034 | `scripts/match_duet.py` |
| `recovered/f038.txt` | F038 | `scripts/soggetto.py` |

`recovered/` holds only what the scripts printed on 2026-12-18, taken from the first session's log. Timing lines and folder paths are removed. It holds no messages and no commands.

`rerun/` holds output made today. The eight scripts give the same numbers as on 2026-12-18, so their old output is not kept.
