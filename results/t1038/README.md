# T1038: replay of T391

**Verdict: supported.** T391's script, rerun unchanged, writes a `t391.md` and a `run.log` that are byte-identical to
T391's. All 199 cells match, and every decisive number in F402 is rebuilt from the replay.

One sentence of F402 is wrong, both in the original output and in the replay. "IT2a within .02" does not hold for
template H in B: ZL 5.905 (`results/t391/t391.md:44`) against IT2a 5.877 (`results/t391/t391.md:46`), a gap of .028.
F402 is `findings.csv:403`. The bound is not decisive and the row was not edited.

The issue says no replay of T391 was in the ledger. T646 and T821 had already rerun the script on ZL through a
file-swapping wrapper, and both outputs are byte-identical to T391's.

`dl/bible/Finnish.xml` was rewritten after T391. The Finnish rows are unchanged.

## Commands

| Command | Exit | Note |
|---|---:|---|
| `scripts/t1038_run.sh` | 0 | 27 s, one process at nice 10 |
| `cmp results/t391/t391.md results/t1038/replay/t391.md` | 0 | identical |
| `cmp results/t391/run.log results/t1038/replay/run.log` | 0 | identical |
| `python3.14 -I -B scripts/t1038_compare.py results/t391/t391.md results/t1038/replay/t391.md findings.csv results/t1038/compare.md` | 0 | tables below |

`scripts/t1038_run.sh` runs, from `~/Source/voynich-research`:

```
nice -n 10 python3.14 -I -B <worktree>/scripts/t391_vowel_placement.py . ~/Source/voynich-log/dl/bible \
  <worktree>/scripts ~/Source/voynich-log/dl <worktree>/results/t1038/replay/t391.md
```

No T391 script was patched. The compare script was checked on a copy with one A* value changed; it flagged the cell
and the two F402 quantities that depend on it.

Result file: 199 cells, 0 differ. F402: 29 quantities, 1 differ (0 of them other than the ZL to IT2a bound).

## Result file, cell by cell

| Row | Column | T391 (line) | Replay (line) | Same |
|---|---|---:|---:|---|
| Latin | vowels found | aeiou (7) | aeiou (7) | yes |
| Latin | token agreement | 100% (7) | 100% (7) | yes |
| Italian | vowels found | aeiou (8) | aeiou (8) | yes |
| Italian | token agreement | 100% (8) | 100% (8) | yes |
| German | vowels found | aceiopu (9) | aceiopu (9) | yes |
| German | token agreement | 97% (9) | 97% (9) | yes |
| French | vowels found | aeiouy (10) | aeiouy (10) | yes |
| French | token agreement | 100% (10) | 100% (10) | yes |
| Spanish | vowels found | aeiou (11) | aeiou (11) | yes |
| Spanish | token agreement | 98% (11) | 98% (11) | yes |
| Czech | vowels found | aeiouy (12) | aeiouy (12) | yes |
| Czech | token agreement | 100% (12) | 100% (12) | yes |
| Polish | vowels found | aehiosuy (13) | aehiosuy (13) | yes |
| Polish | token agreement | 94% (13) | 94% (13) | yes |
| Hungarian | vowels found | aceiouy (14) | aceiouy (14) | yes |
| Hungarian | token agreement | 100% (14) | 100% (14) | yes |
| Finnish | vowels found | aeiouy (15) | aeiouy (15) | yes |
| Finnish | token agreement | 100% (15) | 100% (15) | yes |
| Turkish | vowels found | aeiou (16) | aeiou (16) | yes |
| Turkish | token agreement | 96% (16) | 96% (16) | yes |
| controls | line | Sukhotin control: pass; leave-one-out panel classification 19/19: pass. (18) | Sukhotin control: pass; leave-one-out panel classification 19/19: pass. (18) | yes |
| Latin | group | letter (24) | letter (24) | yes |
| Latin | A* | 1.356 (24) | 1.356 (24) | yes |
| Latin | V first | 0.291 (24) | 0.291 (24) | yes |
| Latin | V interior | 0.523 (24) | 0.523 (24) | yes |
| Latin | V last | 0.330 (24) | 0.330 (24) | yes |
| Latin | 3-runs | 0.067 (24) | 0.067 (24) | yes |
| Latin | template H | 6.424 (24) | 6.424 (24) | yes |
| Italian | group | letter (25) | letter (25) | yes |
| Italian | A* | 1.271 (25) | 1.271 (25) | yes |
| Italian | V first | 0.188 (25) | 0.188 (25) | yes |
| Italian | V interior | 0.425 (25) | 0.425 (25) | yes |
| Italian | V last | 0.893 (25) | 0.893 (25) | yes |
| Italian | 3-runs | 0.041 (25) | 0.041 (25) | yes |
| Italian | template H | 5.333 (25) | 5.333 (25) | yes |
| German | group | letter (26) | letter (26) | yes |
| German | A* | 1.247 (26) | 1.247 (26) | yes |
| German | V first | 0.278 (26) | 0.278 (26) | yes |
| German | V interior | 0.548 (26) | 0.548 (26) | yes |
| German | V last | 0.188 (26) | 0.188 (26) | yes |
| German | 3-runs | 0.054 (26) | 0.054 (26) | yes |
| German | template H | 5.405 (26) | 5.405 (26) | yes |
| French | group | letter (27) | letter (27) | yes |
| French | A* | 1.217 (27) | 1.217 (27) | yes |
| French | V first | 0.221 (27) | 0.221 (27) | yes |
| French | V interior | 0.541 (27) | 0.541 (27) | yes |
| French | V last | 0.347 (27) | 0.347 (27) | yes |
| French | 3-runs | 0.059 (27) | 0.059 (27) | yes |
| French | template H | 5.575 (27) | 5.575 (27) | yes |
| Spanish | group | letter (28) | letter (28) | yes |
| Spanish | A* | 1.325 (28) | 1.325 (28) | yes |
| Spanish | V first | 0.192 (28) | 0.192 (28) | yes |
| Spanish | V interior | 0.516 (28) | 0.516 (28) | yes |
| Spanish | V last | 0.530 (28) | 0.530 (28) | yes |
| Spanish | 3-runs | 0.030 (28) | 0.030 (28) | yes |
| Spanish | template H | 5.223 (28) | 5.223 (28) | yes |
| Czech | group | letter (29) | letter (29) | yes |
| Czech | A* | 1.397 (29) | 1.397 (29) | yes |
| Czech | V first | 0.111 (29) | 0.111 (29) | yes |
| Czech | V interior | 0.442 (29) | 0.442 (29) | yes |
| Czech | V last | 0.597 (29) | 0.597 (29) | yes |
| Czech | 3-runs | 0.058 (29) | 0.058 (29) | yes |
| Czech | template H | 5.421 (29) | 5.421 (29) | yes |
| Polish | group | letter (30) | letter (30) | yes |
| Polish | A* | 1.288 (30) | 1.288 (30) | yes |
| Polish | V first | 0.266 (30) | 0.266 (30) | yes |
| Polish | V interior | 0.521 (30) | 0.521 (30) | yes |
| Polish | V last | 0.704 (30) | 0.704 (30) | yes |
| Polish | 3-runs | 0.116 (30) | 0.116 (30) | yes |
| Polish | template H | 6.393 (30) | 6.393 (30) | yes |
| Hungarian | group | letter (31) | letter (31) | yes |
| Hungarian | A* | 1.427 (31) | 1.427 (31) | yes |
| Hungarian | V first | 0.264 (31) | 0.264 (31) | yes |
| Hungarian | V interior | 0.487 (31) | 0.487 (31) | yes |
| Hungarian | V last | 0.289 (31) | 0.289 (31) | yes |
| Hungarian | 3-runs | 0.050 (31) | 0.050 (31) | yes |
| Hungarian | template H | 5.883 (31) | 5.883 (31) | yes |
| Finnish | group | letter (32) | letter (32) | yes |
| Finnish | A* | 1.330 (32) | 1.330 (32) | yes |
| Finnish | V first | 0.190 (32) | 0.190 (32) | yes |
| Finnish | V interior | 0.526 (32) | 0.526 (32) | yes |
| Finnish | V last | 0.554 (32) | 0.554 (32) | yes |
| Finnish | 3-runs | 0.014 (32) | 0.014 (32) | yes |
| Finnish | template H | 6.382 (32) | 6.382 (32) | yes |
| Turkish | group | letter (33) | letter (33) | yes |
| Turkish | A* | 1.471 (33) | 1.471 (33) | yes |
| Turkish | V first | 0.240 (33) | 0.240 (33) | yes |
| Turkish | V interior | 0.436 (33) | 0.436 (33) | yes |
| Turkish | V last | 0.397 (33) | 0.397 (33) | yes |
| Turkish | 3-runs | 0.113 (33) | 0.113 (33) | yes |
| Turkish | template H | 6.158 (33) | 6.158 (33) | yes |
| Latin homophonic | group | letter (34) | letter (34) | yes |
| Latin homophonic | A* | 1.363 (34) | 1.363 (34) | yes |
| Latin homophonic | V first | 0.709 (34) | 0.709 (34) | yes |
| Latin homophonic | V interior | 0.473 (34) | 0.473 (34) | yes |
| Latin homophonic | V last | 0.670 (34) | 0.670 (34) | yes |
| Latin homophonic | 3-runs | 0.059 (34) | 0.059 (34) | yes |
| Latin homophonic | template H | 6.412 (34) | 6.412 (34) | yes |
| Latin verbose 1 | group | verbose (35) | verbose (35) | yes |
| Latin verbose 1 | A* | 1.270 (35) | 1.270 (35) | yes |
| Latin verbose 1 | V first | 0.577 (35) | 0.577 (35) | yes |
| Latin verbose 1 | V interior | 0.477 (35) | 0.477 (35) | yes |
| Latin verbose 1 | V last | 0.297 (35) | 0.297 (35) | yes |
| Latin verbose 1 | 3-runs | 0.278 (35) | 0.278 (35) | yes |
| Latin verbose 1 | template H | 9.267 (35) | 9.267 (35) | yes |
| Latin verbose 2 | group | verbose (36) | verbose (36) | yes |
| Latin verbose 2 | A* | 1.262 (36) | 1.262 (36) | yes |
| Latin verbose 2 | V first | 0.619 (36) | 0.619 (36) | yes |
| Latin verbose 2 | V interior | 0.480 (36) | 0.480 (36) | yes |
| Latin verbose 2 | V last | 0.227 (36) | 0.227 (36) | yes |
| Latin verbose 2 | 3-runs | 0.288 (36) | 0.288 (36) | yes |
| Latin verbose 2 | template H | 9.296 (36) | 9.296 (36) | yes |
| Italian homophonic | group | letter (37) | letter (37) | yes |
| Italian homophonic | A* | 1.269 (37) | 1.269 (37) | yes |
| Italian homophonic | V first | 0.811 (37) | 0.811 (37) | yes |
| Italian homophonic | V interior | 0.575 (37) | 0.575 (37) | yes |
| Italian homophonic | V last | 0.107 (37) | 0.107 (37) | yes |
| Italian homophonic | 3-runs | 0.041 (37) | 0.041 (37) | yes |
| Italian homophonic | template H | 5.337 (37) | 5.337 (37) | yes |
| Italian verbose 1 | group | verbose (38) | verbose (38) | yes |
| Italian verbose 1 | A* | 1.282 (38) | 1.282 (38) | yes |
| Italian verbose 1 | V first | 0.607 (38) | 0.607 (38) | yes |
| Italian verbose 1 | V interior | 0.463 (38) | 0.463 (38) | yes |
| Italian verbose 1 | V last | 0.525 (38) | 0.525 (38) | yes |
| Italian verbose 1 | 3-runs | 0.216 (38) | 0.216 (38) | yes |
| Italian verbose 1 | template H | 8.283 (38) | 8.283 (38) | yes |
| Italian verbose 2 | group | verbose (39) | verbose (39) | yes |
| Italian verbose 2 | A* | 1.245 (39) | 1.245 (39) | yes |
| Italian verbose 2 | V first | 0.640 (39) | 0.640 (39) | yes |
| Italian verbose 2 | V interior | 0.514 (39) | 0.514 (39) | yes |
| Italian verbose 2 | V last | 0.726 (39) | 0.726 (39) | yes |
| Italian verbose 2 | 3-runs | 0.270 (39) | 0.270 (39) | yes |
| Italian verbose 2 | template H | 7.943 (39) | 7.943 (39) | yes |
| German homophonic | group | letter (40) | letter (40) | yes |
| German homophonic | A* | 1.248 (40) | 1.248 (40) | yes |
| German homophonic | V first | 0.278 (40) | 0.278 (40) | yes |
| German homophonic | V interior | 0.548 (40) | 0.548 (40) | yes |
| German homophonic | V last | 0.188 (40) | 0.188 (40) | yes |
| German homophonic | 3-runs | 0.054 (40) | 0.054 (40) | yes |
| German homophonic | template H | 5.405 (40) | 5.405 (40) | yes |
| German verbose 1 | group | verbose (41) | verbose (41) | yes |
| German verbose 1 | A* | 1.307 (41) | 1.307 (41) | yes |
| German verbose 1 | V first | 0.835 (41) | 0.835 (41) | yes |
| German verbose 1 | V interior | 0.458 (41) | 0.458 (41) | yes |
| German verbose 1 | V last | 0.495 (41) | 0.495 (41) | yes |
| German verbose 1 | 3-runs | 0.202 (41) | 0.202 (41) | yes |
| German verbose 1 | template H | 7.736 (41) | 7.736 (41) | yes |
| German verbose 2 | group | verbose (42) | verbose (42) | yes |
| German verbose 2 | A* | 1.260 (42) | 1.260 (42) | yes |
| German verbose 2 | V first | 0.845 (42) | 0.845 (42) | yes |
| German verbose 2 | V interior | 0.417 (42) | 0.417 (42) | yes |
| German verbose 2 | V last | 0.317 (42) | 0.317 (42) | yes |
| German verbose 2 | 3-runs | 0.222 (42) | 0.222 (42) | yes |
| German verbose 2 | template H | 7.755 (42) | 7.755 (42) | yes |
| Voynich ZL A | group | ? (43) | ? (43) | yes |
| Voynich ZL A | vowel-like symbols | a e n o y (43) | a e n o y (43) | yes |
| Voynich ZL A | A* | 1.262 (43) | 1.262 (43) | yes |
| Voynich ZL A | V first | 0.251 (43) | 0.251 (43) | yes |
| Voynich ZL A | V interior | 0.525 (43) | 0.525 (43) | yes |
| Voynich ZL A | V last | 0.532 (43) | 0.532 (43) | yes |
| Voynich ZL A | 3-runs | 0.094 (43) | 0.094 (43) | yes |
| Voynich ZL A | template H | 5.496 (43) | 5.496 (43) | yes |
| Voynich ZL A | nearest | letter (43) | letter (43) | yes |
| Voynich ZL A | distance to letter | 1.22 (43) | 1.22 (43) | yes |
| Voynich ZL A | distance to verbose | 3.53 (43) | 3.53 (43) | yes |
| Voynich ZL B | group | ? (44) | ? (44) | yes |
| Voynich ZL B | vowel-like symbols | a e n o y (44) | a e n o y (44) | yes |
| Voynich ZL B | A* | 1.303 (44) | 1.303 (44) | yes |
| Voynich ZL B | V first | 0.298 (44) | 0.298 (44) | yes |
| Voynich ZL B | V interior | 0.491 (44) | 0.491 (44) | yes |
| Voynich ZL B | V last | 0.690 (44) | 0.690 (44) | yes |
| Voynich ZL B | 3-runs | 0.136 (44) | 0.136 (44) | yes |
| Voynich ZL B | template H | 5.905 (44) | 5.905 (44) | yes |
| Voynich ZL B | nearest | letter (44) | letter (44) | yes |
| Voynich ZL B | distance to letter | 1.51 (44) | 1.51 (44) | yes |
| Voynich ZL B | distance to verbose | 3.08 (44) | 3.08 (44) | yes |
| Voynich IT A | group | ? (45) | ? (45) | yes |
| Voynich IT A | vowel-like symbols | a e n o y (45) | a e n o y (45) | yes |
| Voynich IT A | A* | 1.265 (45) | 1.265 (45) | yes |
| Voynich IT A | V first | 0.251 (45) | 0.251 (45) | yes |
| Voynich IT A | V interior | 0.525 (45) | 0.525 (45) | yes |
| Voynich IT A | V last | 0.533 (45) | 0.533 (45) | yes |
| Voynich IT A | 3-runs | 0.095 (45) | 0.095 (45) | yes |
| Voynich IT A | template H | 5.502 (45) | 5.502 (45) | yes |
| Voynich IT A | nearest | letter (45) | letter (45) | yes |
| Voynich IT A | distance to letter | 1.20 (45) | 1.20 (45) | yes |
| Voynich IT A | distance to verbose | 3.53 (45) | 3.53 (45) | yes |
| Voynich IT B | group | ? (46) | ? (46) | yes |
| Voynich IT B | vowel-like symbols | a e n o y (46) | a e n o y (46) | yes |
| Voynich IT B | A* | 1.303 (46) | 1.303 (46) | yes |
| Voynich IT B | V first | 0.300 (46) | 0.300 (46) | yes |
| Voynich IT B | V interior | 0.490 (46) | 0.490 (46) | yes |
| Voynich IT B | V last | 0.687 (46) | 0.687 (46) | yes |
| Voynich IT B | 3-runs | 0.140 (46) | 0.140 (46) | yes |
| Voynich IT B | template H | 5.877 (46) | 5.877 (46) | yes |
| Voynich IT B | nearest | letter (46) | letter (46) | yes |
| Voynich IT B | distance to letter | 1.52 (46) | 1.52 (46) | yes |
| Voynich IT B | distance to verbose | 3.06 (46) | 3.06 (46) | yes |
| verdict | line | Verdict: letter-like placement. (48) | Verdict: letter-like placement. (48) | yes |

## Findings row F402 (findings.csv record 403)

| Quantity | F402 says | Replay gives | Decisive | Same |
|---|---|---|---|---|
| vowel-like glyphs | a e n o y | a e n o y | yes | yes |
| Voynich A* range | A* 1.26-1.30 | A* 1.26-1.30 | yes | yes |
| language A* range | languages 1.22-1.47 | languages 1.22-1.47 | yes | yes |
| Voynich first share | first .25-.30 | first .25-.30 | yes | yes |
| Voynich interior share | interior .49-.53 | interior .49-.53 | yes | yes |
| Voynich last share | last .53-.69 | last .53-.69 | yes | yes |
| Voynich 3-runs | one class .09-.14 | one class .09-.14 | yes | yes |
| language 3-runs | (languages .01-.12) | (languages .01-.12) | yes | yes |
| Voynich template H | entropy 5.5-5.9 bits | entropy 5.5-5.9 bits | yes | yes |
| language template H | (5.2-6.4) | (5.2-6.4) | yes | yes |
| distance to letter centroid | distance 1.2-1.5 | distance 1.2-1.5 | yes | yes |
| distance to verbose centroid | (3.1-3.5) | (3.1-3.5) | yes | yes |
| verbose 3-runs | (.20-.29) | (.20-.29) | yes | yes |
| verbose template H | (7.7-9.3) | (7.7-9.3) | yes | yes |
| ZL A A* | A* ZL A 1.262 | A* ZL A 1.262 | yes | yes |
| ZL B A* | ZL B 1.303 | ZL B 1.303 | yes | yes |
| ZL first A/B | .251/.298 | .251/.298 | yes | yes |
| ZL interior A/B | .525/.491 | .525/.491 | yes | yes |
| ZL last A/B | .532/.690 | .532/.690 | yes | yes |
| ZL 3-runs A/B | .094/.136 | .094/.136 | yes | yes |
| ZL template H A/B | 5.50/5.91 | 5.50/5.91 | yes | yes |
| ZL letter distance A/B | 1.22/1.51 | 1.22/1.51 | yes | yes |
| ZL verbose distance A/B | 3.53/3.08 | 3.53/3.08 | yes | yes |
| token agreement range | 94-100% | 94-100% | yes | yes |
| leave-one-out | 19/19 | 19/19 | yes | yes |
| A 3-runs, ZL / IT | .094 / .095 | .094 / .095 | no | yes |
| B 3-runs, ZL / IT | .136 / .140 | .136 / .140 | no | yes |
| top of natural 3-runs | Polish .116, Turkish .113 | Polish .116, Turkish .113 | no | yes |
| largest ZL to IT2a gap | within .02 | 0.028 (template H, B) | no | NO |
