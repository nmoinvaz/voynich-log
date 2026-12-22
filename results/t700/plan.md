# T700 plan: are items 9 and 11 shared by every hand?

Written and committed before any per-hand value of the real text. The gate reads only plants, pours and pooled ZL values.

## Hypothesis and falsifier

Items 9 (marks behave like letters) and 11 (lines made to fit) were measured on pooled text. If they belong to the writing system, every hand with enough text shows them. If they are one scribe's habit, one hand shows them. "Shared" is falsified for a statistic when a testable hand is not positive.

## Statistics, nulls and thresholds

T389's panel (`scripts/t389_panel.py`) has no function for item 9 or item 11. The original tasks' functions are imported unchanged instead.

| Item | Key | Function | Null | Positive |
|---|---|---|---|---|
| 9 | next | T619 `sample` and `score`, frame + section + q, one-slot words | marks permuted inside each group | z >= 3 |
| 9 | prime_plume | T383a `tokens` and `measure`, prime | marks permuted inside (frame, page), 300 | z >= 5 |
| 9 | prime_loop | the same, k/t | the same | z >= 5 |
| 11 | G | T434a `gstat` | page bootstrap, 1,000 | CI upper < half the median G of the five greedy pours on the hand's pairs |
| 11 | F | T434b `fstat` | page bootstrap, 1,000 | CI lower > M, the mean of the Naibbe and Timm threshold and fit F on the hand's lines |
| 9 | next_t383 | T383a `measure`, next (the z 7.4 of STRUCTURE) | as prime | descriptive only: T383 planted nothing for it |

## Pooled values reproduced

| Value | ZL3b | IT2a | Published |
|---|---:|---:|---|
| plume, next word, T383a z (seed 383, script rerun) | 7.36 | | 7.4 / 7.3 |
| plume, next word, T619 gap (points) / z | 8.19 / 8.23 | 7.97 / 7.90 | T619 table |
| plume, nearby, z / O/E | 5.38 / 1.100 | 6.57 / 1.094 | 5.1 / 5.9, +10% |
| loop, nearby, z / O/E | 6.38 / 1.101 | 5.61 / 1.096 | 6.1 / 5.6, +10% |
| G | -0.115 | -0.068 | -.12 / -.07 |
| F | 0.218 | 0.179 | .22 / .18 |

The z values for plume and loop come from a fresh seed-383 stream and differ from T383a's by permutation noise. Rerunning `t383_context.py` whole gives 7.36, 5.11 and 6.08.

## Plants and gate

Plant strengths are set on pooled ZL only and used for both readings and every hand (`calibration.json`). Each hand gets 20 draws. It is testable for a statistic when at least 16 half-strength plants are positive.

| Key | Plant, from | Structure removed | Half the pooled ZL effect |
|---|---|---|---|
| next | T619: ch turned to sh before q | marks shuffled in frame + section | gap 4.1 points |
| prime_plume, prime_loop | T383a's Latin priming rule: copy the prior slot's mark | marks shuffled in (frame, page) | O/E 1.05 after a marked slot |
| G | T434a: threshold break against greedy, mixed line by line, on the hand's own words poured into its lines | greedy break (G = .52) | G = .20, midway between greedy and the manuscript |
| F | T434b: fit rule (K = 5) against threshold, mixed line by line, on the same pour | threshold break (F = .03) | F = .13 |

A full-strength gate is reported beside and decides nothing: the full T619 gap and priming excess, T434a's pure threshold pour, T434b's pure fit pour (F = .16, short of the manuscript's .22).

G is an absence: the trait is that breaks ignore the next word. At half strength the planted G (.20) sits just under the bar (.26), so G was expected to fail this gate by construction. The rule is applied as written.

Hands with under 50 lines are not gated. Hand is the page's `$H`, read through T668's loader. f115r (`$H=@`) and pages without a hand are left out. `A-1` is Currier A without hand 1.

## Verdict rule

Per key: untestable if fewer than two of hands 1 to 5 pass. Shared if every testable hand is positive. One hand's if exactly one testable hand is positive and the others are not. Else mixed. ZL3b decides and IT2a is beside.

Per item (item 9: next, prime_plume, prime_loop; item 11: G, F): the verdict its testable keys agree on, mixed if they differ, untestable if none is testable. Untestable keys are named with the item verdict.

Hands that fail a gate are still printed, marked untestable. They do not count.

## Not run per hand

T434g, i, k and l (split words, page ends, narrow lines, lone last words) are outside the issue's statement of item 11.

## Gate results

Half decides. Full is beside. Removed is the plant at strength zero: false positives.

### ZL3b

| Key | Hand | Lines | n | Half of 20 | Full of 20 | Removed of 20 | Gate |
|---|---|---|---|---|---|---|---|
| next | 1 | 1477 | 3912 | 3 | 15 | 0 | untestable |
| next | 2 | 1227 | 3506 | 3 | 16 | 0 | untestable |
| next | 3 | 1186 | 3970 | 5 | 20 | 0 | untestable |
| next | 4 | 89 | 0 | 0 | 0 | 0 | untestable |
| next | 5 | 94 | 319 | 0 | 0 | 0 | untestable |
| next | A-1 | 80 | 208 | 0 | 0 | 0 | untestable |
| prime_plume | 1 | 1477 | 4926 | 0 | 0 | 0 | untestable |
| prime_plume | 2 | 1227 | 4000 | 0 | 0 | 0 | untestable |
| prime_plume | 3 | 1186 | 4546 | 0 | 3 | 0 | untestable |
| prime_plume | 4 | 89 | 0 | 0 | 0 | 0 | untestable |
| prime_plume | 5 | 94 | 382 | 0 | 0 | 0 | untestable |
| prime_plume | A-1 | 80 | 247 | 0 | 0 | 0 | untestable |
| prime_loop | 1 | 1477 | 3543 | 0 | 0 | 0 | untestable |
| prime_loop | 2 | 1227 | 4540 | 0 | 9 | 0 | untestable |
| prime_loop | 3 | 1186 | 5409 | 0 | 5 | 0 | untestable |
| prime_loop | 4 | 89 | 0 | 0 | 0 | 0 | untestable |
| prime_loop | 5 | 94 | 430 | 0 | 0 | 0 | untestable |
| prime_loop | A-1 | 80 | 342 | 0 | 0 | 0 | untestable |
| G | 1 | 1477 | 674 | 2 | 4 | 0 | untestable |
| G | 2 | 1227 | 746 | 1 | 5 | 0 | untestable |
| G | 3 | 1186 | 767 | 2 | 8 | 0 | untestable |
| G | 4 | 89 | 14 | 2 | 1 | 0 | untestable |
| G | 5 | 94 | 42 | 3 | 5 | 1 | untestable |
| G | A-1 | 80 | 62 | 7 | 7 | 4 | untestable |
| F | 1 | 1477 | 714 | 19 | 20 | 0 | testable |
| F | 2 | 1227 | 773 | 18 | 20 | 0 | testable |
| F | 3 | 1186 | 746 | 19 | 20 | 0 | testable |
| F | 4 | 89 | 19 | 10 | 8 | 2 | untestable |
| F | 5 | 94 | 45 | 9 | 12 | 0 | untestable |
| F | A-1 | 80 | 66 | 11 | 15 | 1 | untestable |

### IT2a

| Key | Hand | Lines | n | Half of 20 | Full of 20 | Removed of 20 | Gate |
|---|---|---|---|---|---|---|---|
| next | 1 | 1477 | 3929 | 2 | 15 | 0 | untestable |
| next | 2 | 1228 | 3519 | 3 | 15 | 0 | untestable |
| next | 3 | 1185 | 3996 | 3 | 18 | 0 | untestable |
| next | 4 | 88 | 0 | 0 | 0 | 0 | untestable |
| next | 5 | 94 | 326 | 0 | 0 | 0 | untestable |
| next | A-1 | 80 | 210 | 0 | 0 | 0 | untestable |
| prime_plume | 1 | 1477 | 4955 | 0 | 2 | 0 | untestable |
| prime_plume | 2 | 1228 | 4008 | 0 | 1 | 0 | untestable |
| prime_plume | 3 | 1185 | 4569 | 0 | 2 | 0 | untestable |
| prime_plume | 4 | 88 | 0 | 0 | 0 | 0 | untestable |
| prime_plume | 5 | 94 | 394 | 0 | 0 | 0 | untestable |
| prime_plume | A-1 | 80 | 251 | 0 | 0 | 0 | untestable |
| prime_loop | 1 | 1477 | 3554 | 0 | 0 | 0 | untestable |
| prime_loop | 2 | 1228 | 4553 | 0 | 10 | 0 | untestable |
| prime_loop | 3 | 1185 | 5427 | 0 | 7 | 0 | untestable |
| prime_loop | 4 | 88 | 0 | 0 | 0 | 0 | untestable |
| prime_loop | 5 | 94 | 434 | 0 | 0 | 0 | untestable |
| prime_loop | A-1 | 80 | 342 | 0 | 0 | 0 | untestable |
| G | 1 | 1477 | 725 | 1 | 2 | 0 | untestable |
| G | 2 | 1228 | 820 | 1 | 6 | 0 | untestable |
| G | 3 | 1185 | 851 | 0 | 4 | 0 | untestable |
| G | 4 | 88 | 16 | 1 | 2 | 0 | untestable |
| G | 5 | 94 | 43 | 3 | 4 | 2 | untestable |
| G | A-1 | 80 | 71 | 6 | 10 | 3 | untestable |
| F | 1 | 1477 | 750 | 12 | 20 | 0 | untestable |
| F | 2 | 1228 | 821 | 17 | 20 | 0 | testable |
| F | 3 | 1185 | 799 | 15 | 20 | 0 | untestable |
| F | 4 | 88 | 20 | 1 | 3 | 2 | untestable |
| F | 5 | 94 | 46 | 1 | 7 | 0 | untestable |
| F | A-1 | 80 | 71 | 12 | 15 | 0 | untestable |

Full-strength gate: next passes hands 2 and 3 (ZL3b) and hand 3 (IT2a), G passes none, F passes hands 1 to 3 in both readings. Priming passes none.
