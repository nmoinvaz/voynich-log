# T839: does T829's code do what its rule says?

Verdict: supported. Every pass-or-fail check passed (41 rows in checks.csv, 0 FAIL). Nothing in scripts/t829_* was edited.

Plan: plan.md (written before any check). Checks: `scripts/t839_check.py` (a, b0-b2, b4, c), `scripts/t839_rerun.py` (b3, d).
Logs: check.log, rerun/score.log. Run command: `uv run --python python3.13 --with numpy python -I -B scripts/t839_check.py dl/ivtff results/t839`, then the same for `t829_junction.py dl/ivtff results/t839/rerun score` (with T829's gate.json and placebo.json copied in) and `t839_rerun.py results/t839`.

## Results

| Check | Result |
|---|---|
| a1 20 held draws per reading (Random(839)), ZL and IT2a, B and A: permutation, page, first glyph, paragraph-first line, last glyph, length-token pairing | 0 violations in 8 readings |
| a2 same with the last two glyphs held | 0 violations in 8 readings |
| a2 rebuilt text: every adjacent last-glyph / first-glyph pair across all words equals the original | 0 changed junctions; 0 ineligible words moved |
| a-control the same checker on T806's free draws | sees 171,580 (ZL B) last-glyph and junction changes, so it can fail |
| a0, b0 eligible slots and the E1-E3 pair sets rederived from the pages | equal in 4 readings |
| b1 `t806_tie.brute` against `t806_tie.test` (T806's own draws) | max diff 1.4e-16 |
| b2 my own per-word loop against `t.test`, free and held draws, ZL and IT2a B | max diff 1.5e-16 |
| b3 free E1, E2, E3, D, L and p against results/t806/score.json, 4 readings | max diff 4e-16 |
| b4 `held_test` is `t.test` on the recelled layout, same draws | identical dict |
| c0 odds tables are constant within a last glyph and within a first glyph | yes (ZL 27 and 24 glyphs, IT2a 20 and 23) |
| c1 glyph-keyed re-implementation of the plant, 3 seeds, gate tilt | bit-identical in ZL and IT2a |
| d rerun of `score` (13 s) against results/t829/score.json | 169 numbers and labels, largest gap 3.9e-16, verdict supported |

F923's figures reproduce: B held D +.0426 of free +.0966 (ZL), +.0430 of +.0934 (IT2a). Holding the second-last glyph too gives .0186 and .0235.

## Items

1. `t829_junction.py:40-41`: the held key is (page, paragraph-first, first glyph, last glyph). `w[-tail:] if tail else ()` guards the `w[-0:]` slip that would hold the whole word. Held. Checked by a1 and a2.
2. `t829_junction.py:35-44, t806_tie.py:99-104`: the exchange is a permutation inside each cell. No slot outside T806's eligible set moves.
3. `t829_junction.py:47-49`: the held statistic is `t.test` itself with only the cells changed, so E1-E3 and D are T806's by construction. Items b1 to b4 confirm the arithmetic with two other loops.
4. `t829_junction.py:69-81`: the plant's odds read `last[previous]` and `first[pool]`, both constant per glyph. The page, the start slot of a run and the random restart at an index gap are the only other inputs. Held.
5. `t829_junction.py:78` (qualification, not a failure): the plant draws with replacement from the whole page and ignores the real first-glyph and paragraph-first cells. Against the real text its first-glyph shares move by TVD .079 (ZL) and .086 (IT2a), its last-glyph shares by .014 and .013, its mean length by +.05, and only 1.3% of slots keep the real word. So it changes the junction, and also the marginals. It does not affect the verdict: the held cells are rebuilt from the planted words (line 163, 40), and the junction arm's held calls are 0 supported of 200 in both files.
6. `t829_run.sh:7-8` (portability): the script hard-codes `$HOME/Source/voynich-log/dl/ivtff` and `python3.14`. Neither exists on this machine; the rerun used `dl/ivtff` and Python 3.13. Results match to 4e-16.
7. `t829_junction.py:217`: the code check against T806's stored D is exact, and it gates the held rows. Good practice; the rerun passes it.

## Not done

The gate (200 runs per arm per file) was not rerun. Its stored json was reused by `score`. The held-exchange and plant code it calls were checked directly above. A gate rerun is a separate task.
