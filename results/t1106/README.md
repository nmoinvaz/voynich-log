# T1106: does T806 reproduce on a replay of its own scripts?

**Supported.** T806's committed scripts give the same results on the current data. The four JSON files and the graph are byte-identical to the committed ones. All 338 JSON values and all 79 quoted numbers match. F901 stands as logged.

The whole of T806 was replayed, with no subset. No old script was changed, no solver was called and nothing was decoded.

## Files

| File | cmp | sha256 of the replay |
|---|---|---|
| fixture.json | identical | `1c2af556a29ce316` |
| gate.json | identical | `dcbecc08a849528c` |
| placebo.json | identical | `8588f49f30a5f6d7` |
| score.json | identical | `66cffb5f491a0c11` |
| t806.svg | identical | `ea13274e399d1fc4` |

Every JSON value, old beside new, is in compare.csv. No replayed file is over 100 kB, so all are committed and there is no texts.sha256.

## Commands

`scripts/t1106_run.sh` ran these from the worktree, one process, with `OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1`.

| Step | Command | Exit | Seconds |
|---|---|---:|---:|
| fixture | `bash scripts/t806_run.sh fixture results/t1106/replay` | 0 | 1 |
| gate | `bash scripts/t806_run.sh gate results/t1106/replay` | 0 | 637 |
| placebo | `bash scripts/t806_run.sh placebo results/t1106/replay` | 0 | 2 |
| score | `bash scripts/t806_run.sh score results/t1106/replay` | 0 | 2 |
| graph | `uv run -q --python python3.14 python -I -B scripts/t1106_graph.py` | 0 | 0 |
| compare | `uv run -q --no-project --with numpy --python python3.14 python -I -B scripts/t1106_compare.py` | 0 | |

A first compare call without `--with numpy` exited on the import, before comparing anything.

## Wrappers

| Script | What |
|---|---|
| scripts/t1106_time.py | times one gate test on exchanged words |
| scripts/t1106_run.sh | runs the five steps and writes run.log |
| scripts/t1106_graph.py | t806_graph.py with its folder line pointed at results/t1106/replay, by sed |
| scripts/t1106_compare.py | writes compare.csv and quoted.md, and recounts the doubtful spaces |

## Not checked

The amendment pilot numbers in results/t806/plan.md and in the tasks.csv row came from a pilot that was not committed. No script can replay them, and none is in the verdict.

ZL's doubtful spaces (1,634, 8.0%) had no committed script either. The compare script recounts them as commas among the separators of B's paragraph loci, and gets the same numbers.

## Every quoted number

| Quantity | Quoted in | T806 | Replay | Same |
|---|---|---:|---:|---|
| B ZL pairs 1 apart | README score table, F901 | 12,815 | 12,815 | yes |
| B ZL E1 | README score table, F901 | +.095 | +.095 | yes |
| B ZL p E1 | README score table | .001 | .001 | yes |
| B ZL E2 | README score table, F901 | +.009 | +.009 | yes |
| B ZL p E2 | README score table | .18 | .18 | yes |
| B ZL E3 | README score table | -.012 | -.012 | yes |
| B ZL D | README score table, F901 | +.097 | +.097 | yes |
| B ZL p D | README score table, F901 | .001 | .001 | yes |
| B ZL L | README score table | -.017 | -.017 | yes |
| B ZL p L | README score table, F901 | .85 | .85 | yes |
| B IT pairs 1 apart | README score table, F901 | 12,540 | 12,540 | yes |
| B IT E1 | README score table, F901 | +.096 | +.096 | yes |
| B IT p E1 | README score table | .001 | .001 | yes |
| B IT E2 | README score table, F901 | +.008 | +.008 | yes |
| B IT p E2 | README score table | .19 | .19 | yes |
| B IT E3 | README score table | -.004 | -.004 | yes |
| B IT D | README score table, F901 | +.093 | +.093 | yes |
| B IT p D | README score table, F901 | .001 | .001 | yes |
| B IT L | README score table | +.019 | +.019 | yes |
| B IT p L | README score table, F901 | .13 | .13 | yes |
| A ZL pairs 1 apart | README score table | 4,261 | 4,261 | yes |
| A ZL E1 | README score table | +.078 | +.078 | yes |
| A ZL p E1 | README score table | .001 | .001 | yes |
| A ZL E2 | README score table | +.001 | +.001 | yes |
| A ZL p E2 | README score table | .49 | .49 | yes |
| A ZL E3 | README score table | +.023 | +.023 | yes |
| A ZL D | README score table, F901 | +.066 | +.066 | yes |
| A ZL p D | README score table | .001 | .001 | yes |
| A ZL L | README score table | +.038 | +.038 | yes |
| A ZL p L | README score table | .08 | .08 | yes |
| A IT pairs 1 apart | README score table | 3,997 | 3,997 | yes |
| A IT E1 | README score table | +.058 | +.058 | yes |
| A IT p E1 | README score table | .001 | .001 | yes |
| A IT E2 | README score table | -.025 | -.025 | yes |
| A IT p E2 | README score table | .93 | .93 | yes |
| A IT E3 | README score table | -.009 | -.009 | yes |
| A IT D | README score table, F901 | +.075 | +.075 | yes |
| A IT p D | README score table | .004 | .004 | yes |
| A IT L | README score table | +.008 | +.008 | yes |
| A IT p L | README score table | .38 | .38 | yes |
| gate ZL match-half, D calls of 200 | README gate table, F901 | 183 | 183 | yes |
| gate IT match-half, D calls of 200 | README gate table, F901 | 183 | 183 | yes |
| gate ZL match, L calls of 200 | README gate table, F901 | 188 | 188 | yes |
| gate IT match, L calls of 200 | README gate table, F901 | 177 | 177 | yes |
| gate ZL nothing, D calls of 200 | README gate table, F901 | 5 | 5 | yes |
| gate IT nothing, D calls of 200 | README gate table, F901 | 10 | 10 | yes |
| gate ZL drift, D calls of 200 | README gate table, F901 | 1 | 1 | yes |
| gate IT drift, D calls of 200 | README gate table, F901 | 0 | 0 | yes |
| gate ZL line, D calls of 200 | README gate table, F901 | 0 | 0 | yes |
| gate IT line, D calls of 200 | README gate table, F901 | 0 | 0 | yes |
| gate ZL shorten, D calls of 200 | README gate table, F901 | 9 | 9 | yes |
| gate IT shorten, D calls of 200 | README gate table, F901 | 10 | 10 | yes |
| gate ZL split, L calls of 200 | README gate table, F901 | 9 | 9 | yes |
| gate IT split, L calls of 200 | README gate table, F901 | 5 | 5 | yes |
| gate result | README | pass | pass | yes |
| placebo ZL p D | README, F901 | .52 | .52 | yes |
| placebo ZL p E1 | README | .12 | .12 | yes |
| placebo ZL E1 | README | +.011 | +.011 | yes |
| placebo ZL L | README, F901 | -.024 | -.024 | yes |
| split arm ZL mean E1 | README, F901 | +.064 | +.064 | yes |
| split arm ZL D calls | README, F901 | 200 | 200 | yes |
| shortening arm ZL mean L | README | -.036 | -.036 | yes |
| placebo IT p D | README, F901 | .55 | .55 | yes |
| placebo IT p E1 | README | .09 | .09 | yes |
| placebo IT E1 | README | +.012 | +.012 | yes |
| placebo IT L | README, F901 | -.050 | -.050 | yes |
| split arm IT mean E1 | README, F901 | +.075 | +.075 | yes |
| split arm IT D calls | README, F901 | 200 | 200 | yes |
| shortening arm IT mean L | README | -.024 | -.024 | yes |
| placebo IT p E2 | README | .02 | .02 | yes |
| placebo values at p <= .05 among E1, E2, D | README (one of six) | IT pE2 | IT pE2 | yes |
| placebo testable | README, plan | yes | yes | yes |
| verdict | README | supported | supported | yes |
| long pairs found | README, F901 | no | no | yes |
| fixture tied E1 | plan | .50 | .50 | yes |
| sha256 ZL3b-n.txt | plan | bf5b6d4ac1e3a51b | bf5b6d4ac1e3a51b | yes |
| sha256 IT2a-n.txt | plan | 7f27a8b0feed8f6d | 7f27a8b0feed8f6d | yes |
| ZL B doubtful spaces (recount) | README, F901 | 1,634 | 1,634 | yes |
| ZL B doubtful spaces, share of separators (recount) | README, F901 | 8.0% | 8.0% | yes |
