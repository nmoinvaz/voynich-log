# T1311: recount of T294 (catchword scan)

**Verdict: supported.** All 28 deciding rows match under T294's convention, and all 88 rows of
checks.csv pass. The blind first pass, under different parse choices, did not match the
page-to-next or random pair counts.

## Results

| Pair | Pages | Exact | One edit |
|---|---:|---:|---:|
| page to next page | 225 | 5 (2.2%) | 25 (11.1%) |
| quire end to next quire start | 17 | 0 | 0 |
| page to random page, seed 1 | 4457 | 45 (1.0%) | 286 (6.4%) |
| random, mean of 2,000 draw sets | 4460 | 52.8 (1.18%) | 283.5 (6.36%) |
| all 50,400 other pairs | 50400 | 1.18% | 6.35% |

The draw-based tolerances are wide: 3 standard deviations is 22 for the random exact count and 47
for the one-edit count. The same draw at seed 1 also gives 4457, 45 and 286 exactly.

## Blind first pass (blind.txt, commit 37cb73ba)

| Value | T294 | Blind |
|---|---:|---:|
| next pairs | 225 | 226 |
| next exact | 5 | 6 |
| next one edit | 25 | 23 |
| quire pairs, exact, one edit | 17, 0, 0 | 17, 0, 0 |
| random pairs | 4457 | 4480 |
| random exact | 45 | 47 |
| random one edit | 286 | 266 |

It kept fRos, split at drawing markers and kept words with rare or doubtful glyphs. It was not
blind to the values printed in results/t294.md (see plan.md). `t1311_recount.py blind` still gives
these numbers, in a longer layout than the committed blind.txt.

## Unstated steps

unstated.csv gives each step's effect, changed one at a time from T294's convention. None changes a
quire count.

| Step | T294's code | Next exact, one edit under the other reading |
|---|---|---:|
| fRos | left out by the header pattern | 6, 26 (226 pairs) |
| words with `?`, apostrophe, `@NNN;` | dropped before the 3-word cut | 5, 23 |
| 4 letters | EVA characters, not glyphs | 3, 13 |
| 3-word cut and length filter | cut first | 6, 32 |
| foot pool without labels | labels included | 4, 21 |
| comma | a space | 4, 22 |
| title lines (Pt) | paragraph text | 5, 24 |
| drawing markers | deleted, joining words | 5, 25 |
| pages with no words | left out | 5, 25 |
| random draws hitting self or next | dropped | 5, 25 |
| seed | 1 | 5, 25 |

Also unstated and not varied: "next page" is the next header in file order, so foldout panels
follow the file and missing folios are skipped over.

## Text slips

1. results/t294.md:1 says "words >= 4 glyph letters". The code counts EVA characters, so `ch`
   counts as two. Counting glyphs gives 3 exact and 13 one-edit next-page matches.
2. results/t294.md:9 is headed "Quire ends with any match:" and lists all 17 quire ends. None has a
   match.
3. results/t294.md:20-22 and :27 cut the foot to its first 8 words without saying so.
4. findings.csv:297 (F296) and results/t294.md:6 count 17 quire ends. Four pairs have nothing to
   match on one side: f32v (no foot word of 4 letters), f68v1 (empty foot), f71r and f73r (no
   paragraph text). Only 13 quire turns could show a match.
5. findings.csv:297 says "about twice chance". One edit is 11.1% against 6.4%, a ratio of 1.7. The
   seed-1 exact chance rate of 1.0% is also low: the rate over all pairs is 1.18%.

## What ran

Python 3.14, standard library, one process at nice 10, from the worktree root.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1311_recount.py blind` | 0 |
| `python3.14 -I -B scripts/t1311_recount.py > results/t1311/run.txt` | 0 |
| second run of the same | 0 |
| `cmp` of run.txt, checks.csv and unstated.csv between the two runs | 0 |

The second command writes checks.csv and unstated.csv. Data: dl/ivtff/ZL3b-n.txt, SHA-256
bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc, the same as T294's copy.

F296's later notes from T785, T822 and T828 were not recounted. The T866 drawing-marker figures
(45 to 50, 286 to 298) were reproduced.

The issue names another runner and Python 3.10. This run was on macOS with Python 3.14.
