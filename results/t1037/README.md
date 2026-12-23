# T1037: replay of T385 on its committed scripts

## Verdict

**Supported.** T385 reproduces. All ten scripts ran unchanged and exited 0. Every line they wrote is identical to the same line in `results/t385/`.

- Five files are byte-identical.
- The other five differ only by lines that were added to `results/t385/` by hand (commits aa3a7c06 and 520c0aaa). No script prints them.
- The verdicts of F403, F404 and F405 rest on numbers that all reproduce.

## One error in the ledger

F404 says the positive plant added "only 7-9 points". The gain is +8.0 (ZL) and **+6.4** (IT2a).

| | ZL | IT2a |
|---|---:|---:|
| Plant effect, `b_jars.md:11` and `:28` | -3.9 | -7.1 |
| Voynich effect, `b_jars.md:14` and `:31` | -11.9 | -13.5 |
| Gain | +8.0 | +6.4 |

- The values are the same in `results/t385/` and in the replay, so this is not a replay difference. The row was already off when it was logged.
- It is not decisive. The control failed because the plant effect is under +10, and -3.9 and -7.1 both reproduce.
- The cause is not known. nmoinvaz/voynich-log#29 says "about 8 points", which fits ZL only.
- F404 is left as it is.

## Hand-added numbers

| Line in results/t385 | Numbers | Check |
|---|---|---|
| `bp_jars.md:14` | label set effects -7.3/-3.8, -14.3/-8.3, -12.3/-15.2, -8.2/-1.1 | all equal `bx_otherlabels.md` |
| `c_codenames.md:9` | 74 of 434 high tokens (17%), X/df .92 planted and 2.11 real | all equal a new recount, `scripts/t1037_null_plant.py` |
| `cp_codenames.md:5` | smoke run D +0.96, p .27 | not checked: no committed command makes it |
| rule blocks in `a_lists.md`, `b_jars.md`, `c_codenames.md` | thresholds from #29 | not results |

## Commands

Run from the worktree root, with Python 3.14.10. `$V` is `~/Source/voynich-research` (816e49d) and `$L` is `~/Source/voynich-log/dl`.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1037_timing.py $V $L/bible WORK $L` | 0 |
| `scripts/t1037_run.sh WORK` | 0 |
| `python3.14 -I -B scripts/t1037_null_plant.py $V $L/bible WORK $L` | 0 |
| `python3.14 -I -B scripts/t1037_compare.py` (writes this file) | 0 |

`t1037_run.sh` runs `python3.14 -I -B scripts/t385_<name>.py $V $L/bible WORK $L results/t1037/replay/<name>.md`, two at a time at nice -n 10:

| Script | Exit | Seconds |
|---|---:|---:|
| t385_a1p_lists | 0 | 18 |
| t385_a_lists | 0 | 114 |
| t385_ax_minims | 0 | 0 |
| t385_b_jars | 0 | 2 |
| t385_bp_jars | 0 | 0 |
| t385_bx_list | 0 | 0 |
| t385_bx_otherlabels | 0 | 1 |
| t385_c_codenames | 0 | 16 |
| t385_cp_codenames | 0 | 14 |
| t385_cx_explore | 0 | 0 |

No old script was patched and no path fix or worker limit was needed. The plan expected 4 to 8 minutes of one process. The run took 165 s, summed over the scripts.

## Files

| File | Byte-identical | Numbers on identical lines | Lines only in results/t385 | Lines only in the replay |
|---|---|---:|---:|---:|
| a_lists.md | no | 223 | 5 | 0 |
| a1p_lists.md | yes | 235 | 0 | 0 |
| ax_minims.md | yes | 24 | 0 | 0 |
| b_jars.md | no | 160 | 5 | 0 |
| bp_jars.md | no | 42 | 1 | 0 |
| bx_list.md | yes | 526 | 0 | 0 |
| bx_otherlabels.md | yes | 70 | 0 | 0 |
| c_codenames.md | no | 127 | 4 | 0 |
| cp_codenames.md | no | 53 | 1 | 0 |
| cx_explore.md | yes | 41 | 0 | 0 |

## Findings rows against the replay

| Finding | Quantity | Logged | Replay | Replay file:line | Match |
|---|---|---:|---:|---|---|
| F403 | a1' best chey 2-5 share, ZL | .30 | 0.30 | a1p_lists.md:15 | yes |
| F403 | a1' best chey z, ZL | 2.0 | 2.0 | a1p_lists.md:15 | yes |
| F403 | a1' 10% plant z, ZL | 13.7 | 13.7 | a1p_lists.md:11 | yes |
| F403 | a2 dependence ratio, ZL | 1.39 | 1.39 | a_lists.md:32 | yes |
| F403 | a2 variety gain (bits), ZL | .13 | +0.125 | a_lists.md:32 | yes |
| F403 | a2 30% redrawn control ratio, ZL | .25 | 0.25 | a_lists.md:30 | yes |
| F403 | a3 O/E S-B, ZL | 1.10 | 1.10 | a_lists.md:41 | yes |
| F403 | a3 O/E H-B, ZL | 1.45 | 1.45 | a_lists.md:42 | yes |
| F403 | a1' best chey 2-5 share, IT2a | .29 | 0.29 | a1p_lists.md:31 | yes |
| F403 | a1' best chey z, IT2a | 1.7 | 1.7 | a1p_lists.md:31 | yes |
| F403 | a1' 10% plant z, IT2a | 12.4 | 12.4 | a1p_lists.md:27 | yes |
| F403 | a2 dependence ratio, IT2a | .74 | 0.74 | a_lists.md:72 | yes |
| F403 | a2 variety gain (bits), IT2a | .19 | +0.192 | a_lists.md:72 | yes |
| F403 | a2 30% redrawn control ratio, IT2a | .25 | 0.25 | a_lists.md:70 | yes |
| F403 | a3 O/E S-B, IT2a | 1.04 | 1.04 | a_lists.md:81 | yes |
| F403 | a3 O/E H-B, IT2a | 1.33 | 1.33 | a_lists.md:82 | yes |
| F404 | b effect (points), ZL | -11.9 | -11.9 | b_jars.md:14 | yes |
| F404 | b p (labels lower), ZL | .001 | 0.0010 | b_jars.md:14 | yes |
| F404 | b' pharma effect (points), ZL | -11.8 | -11.8 | bp_jars.md:8 | yes |
| F404 | b effect (points), IT2a | -13.5 | -13.5 | b_jars.md:31 | yes |
| F404 | b p (labels lower), IT2a | .0005 | 0.0005 | b_jars.md:31 | yes |
| F404 | b' pharma effect (points), IT2a | -14.3 | -14.3 | bp_jars.md:10 | yes |
| F404 | b' zodiac effect (points), ZL | -7.3 | -7.3 | bx_otherlabels.md:8 | yes |
| F404 | b' zodiac effect (points), IT2a | -3.8 | -3.8 | bx_otherlabels.md:13 | yes |
| F404 | b' astro-cosmo effect (points), ZL | -14.3 | -14.3 | bx_otherlabels.md:9 | yes |
| F404 | b' astro-cosmo effect (points), IT2a | -8.3 | -8.3 | bx_otherlabels.md:14 | yes |
| F404 | b' bath effect (points), ZL | -12.3 | -12.3 | bx_otherlabels.md:10 | yes |
| F404 | b' bath effect (points), IT2a | -15.2 | -15.2 | bx_otherlabels.md:15 | yes |
| F405 | c Delta, even-rate null plant, ZL | +0.69 | +0.69 | c_codenames.md:7 | yes |
| F405 | c Delta, Voynich B, ZL | 1.05 | +1.05 | c_codenames.md:9 | yes |
| F405 | c' D, Voynich B, ZL | 0.99 | +0.99 | cp_codenames.md:9 | yes |
| F405 | c' p, Voynich B, ZL | .040 | 0.0400 | cp_codenames.md:9 | yes |
| F405 | c Delta, even-rate null plant, IT2a | +1.11 | +1.11 | c_codenames.md:10 | yes |
| F405 | c Delta, Voynich B, IT2a | 1.52 | +1.52 | c_codenames.md:12 | yes |
| F405 | c' D, Voynich B, IT2a | 1.55 | +1.55 | cp_codenames.md:12 | yes |
| F405 | c' p, Voynich B, IT2a | .013 | 0.0130 | cp_codenames.md:12 | yes |
| F405 | one-offs per 1,000, bath, ZL | 13.7 | 13.7 | c_codenames.md:22 | yes |
| F405 | one-offs per 1,000, recipes, ZL | 26-34 | 25.7 | c_codenames.md:25 | yes |
| F405 | one-offs per 1,000, herbal, ZL | 26-34 | 29.0 | c_codenames.md:24 | yes |
| F405 | c' p, planted nulls, ZL | >= .01 | 0.0879 | cp_codenames.md:7 | yes |
| F405 | c' p, planted names, ZL | >= .01 | 0.0330 | cp_codenames.md:8 | yes |
| F405 | one-offs per 1,000, bath, IT2a | 11.6 | 11.6 | c_codenames.md:27 | yes |
| F405 | one-offs per 1,000, recipes, IT2a | 26-34 | 26.9 | c_codenames.md:30 | yes |
| F405 | one-offs per 1,000, herbal, IT2a | 26-34 | 34.0 | c_codenames.md:29 | yes |
| F405 | c' p, planted nulls, IT2a | >= .01 | 0.0280 | cp_codenames.md:10 | yes |
| F405 | c' p, planted names, IT2a | >= .01 | 0.0270 | cp_codenames.md:11 | yes |
| F405 | cx Delta hapax, first lines dropped, ZL | .32 | +0.32 | cx_explore.md:8 | yes |
| F405 | cx Delta rare, first lines dropped, ZL | .30 | +0.30 | cx_explore.md:8 | yes |
| F405 | cx Delta hapax, first lines dropped, IT2a | .95 | +0.95 | cx_explore.md:13 | yes |
| F405 | cx Delta rare, first lines dropped, IT2a | .41 | +0.41 | cx_explore.md:13 | yes |
| F403 | caveat: herbal B i-tokens (ZL) | 580 | 580 | a_lists.md:26 | yes |
| F403 | caveat: run length differs, S-B words (%) | 1.6 | 1.6 | ax_minims.md:7 | yes |
| F404 | positive plant gain (points), ZL | 7-9 | +8.0 | b_jars.md:11 minus 14 | yes |
| F404 | positive plant gain (points), IT2a | 7-9 | +6.4 | b_jars.md:28 minus 31 | NO |

## Lines that differ

| File:line | Side | T385 commit | Numbers on the line |
|---|---|---|---:|
| a_lists.md:5 | T385 only | aa3a7c06 | 1 |
| a_lists.md:7 | T385 only | aa3a7c06 | 10 |
| a_lists.md:8 | T385 only | aa3a7c06 | 7 |
| a_lists.md:9 | T385 only | aa3a7c06 | 3 |
| a_lists.md:10 | T385 only | aa3a7c06 | 1 |
| b_jars.md:5 | T385 only | aa3a7c06 | 1 |
| b_jars.md:7 | T385 only | aa3a7c06 | 4 |
| b_jars.md:8 | T385 only | aa3a7c06 | 0 |
| b_jars.md:9 | T385 only | aa3a7c06 | 0 |
| b_jars.md:10 | T385 only | aa3a7c06 | 0 |
| bp_jars.md:14 | T385 only | 520c0aaa | 8 |
| c_codenames.md:5 | T385 only | aa3a7c06 | 1 |
| c_codenames.md:7 | T385 only | aa3a7c06 | 4 |
| c_codenames.md:8 | T385 only | aa3a7c06 | 2 |
| c_codenames.md:9 | T385 only | aa3a7c06 | 6 |
| cp_codenames.md:5 | T385 only | aa3a7c06 | 3 |

## Every number on an identical line

| T385 file:line | Replay line | Row | Numbers (same in both) |
|---|---:|---|---|
| a_lists.md:3 | 3 | Rules fixed in nmoinvaz/voynich-log29 before the run. | 29 |
| a_lists.md:14 | 7 | S-B 285 paragraphs, 10,820 tokens; H-B 66, 3,447; B-B 89, 6, | 285 10,820 66, 3,447 89, 6,226 |
| a_lists.md:18 | 11 | Text / Units tested | 1 2 5 |
| a_lists.md:20 | 13 | Control +: S-B with planted list, 50% of paragraphs / 14 | 50 14 |
| a_lists.md:21 | 14 | Control +: planted list, 25% (power) / 14 | 25 14 |
| a_lists.md:22 | 15 | Control -: Latin Bible poured into S-B / 15 | 15 2 1531, -4.5 0.10 0.19 +6.1 |
| a_lists.md:23 | 16 | Exploratory: Apicius poured into S-B / 5 | 5 2 658, -3.4 0.09 0.19 +3.3 |
| a_lists.md:24 | 17 | Voynich S-B (recipes) / 14 | 14 |
| a_lists.md:25 | 18 | Exploratory: Voynich H-B / 6 | 6 |
| a_lists.md:26 | 19 | Exploratory: Voynich B-B / 10 | 10 |
| a_lists.md:29 | 22 | - Voynich S-B, closest units by CV z: shey (CV z -1.6, gaps  | -1.6 2 5 +0.9 1 0.00 0.05 -1.5 2 5 +0.6 1 0.00 0.04 -0.5 2 5 +0.6 1 0.07 0.02 -0.2 2 5 +0.5 1 0.02 0.05 |
| a_lists.md:33 | 26 | i-tokens: S-B 2,386, H-B 580, B-B 875. k distribution S-B 1: | 2,386, 580, 875 1 0.41 2 0.57 3 0.02 1 0.29 2 0.69 3 0.02 |
| a_lists.md:37 | 30 | Control +: S-B with 30% of k redrawn vs H-B / 0.005 | 30 0.005 0.021 0.25 1.254 0.906 +0.348 |
| a_lists.md:38 | 31 | Control -: S-B alternate pages vs the other half / 0.046 | 0.046 0.021 2.22 1.047 1.031 +0.016 |
| a_lists.md:39 | 32 | Voynich S-B vs H-B / 0.027 | 0.027 0.019 1.39 1.031 0.906 +0.125 |
| a_lists.md:40 | 33 | Exploratory: S-B vs B-B / 0.029 | 0.029 0.086 0.34 1.042 1.134 -0.093 |
| a_lists.md:44 | 37 |  a3: i-word right after the unit (exploratory: a1 flagged no | 2 |
| a_lists.md:48 | 41 | S-B / 231 | 231 210.5 1.10 0.0459 |
| a_lists.md:49 | 42 | H-B / 103 | 103 70.8 1.45 0.0020 |
| a_lists.md:50 | 43 | B-B (exploratory) / 88 | 88 88.8 0.99 0.5749 |
| a_lists.md:54 | 47 | S-B 289 paragraphs, 10,673 tokens; H-B 72, 3,432; B-B 89, 6, | 289 10,673 72, 3,432 89, 6,227 |
| a_lists.md:58 | 51 | Text / Units tested | 1 2 5 |
| a_lists.md:60 | 53 | Control +: S-B with planted list, 50% of paragraphs / 11 | 50 11 |
| a_lists.md:61 | 54 | Control +: planted list, 25% (power) / 11 | 25 11 |
| a_lists.md:62 | 55 | Control -: Latin Bible poured into S-B / 15 | 15 2 1511, -4.4 0.10 0.19 +6.0 |
| a_lists.md:63 | 56 | Exploratory: Apicius poured into S-B / 5 | 5 |
| a_lists.md:64 | 57 | Voynich S-B (recipes) / 11 | 11 |
| a_lists.md:65 | 58 | Exploratory: Voynich H-B / 5 | 5 |
| a_lists.md:66 | 59 | Exploratory: Voynich B-B / 9 | 9 |
| a_lists.md:69 | 62 | - Voynich S-B, closest units by CV z: shey (CV z -1.9, gaps  | -1.9 2 5 +0.1 1 0.00 0.05 -1.0 2 5 -0.4 1 0.00 0.05 -0.1 2 5 -0.7 1 0.04 0.05 +0.2 2 5 +0.6 1 0.00 0.05 |
| a_lists.md:73 | 66 | i-tokens: S-B 2,410, H-B 582, B-B 879. k distribution S-B 1: | 2,410, 582, 879 1 0.42 2 0.55 3 0.02 1 0.29 2 0.70 3 0.02 |
| a_lists.md:77 | 70 | Control +: S-B with 30% of k redrawn vs H-B / 0.009 | 30 0.009 0.037 0.25 1.258 0.857 +0.401 |
| a_lists.md:78 | 71 | Control -: S-B alternate pages vs the other half / 0.051 | 0.051 0.030 1.67 1.057 1.053 +0.004 |
| a_lists.md:79 | 72 | Voynich S-B vs H-B / 0.027 | 0.027 0.036 0.74 1.049 0.857 +0.192 |
| a_lists.md:80 | 73 | Exploratory: S-B vs B-B / 0.034 | 0.034 0.090 0.38 1.052 1.122 -0.070 |
| a_lists.md:84 | 77 |  a3: i-word right after the unit (exploratory: a1 flagged no | 2 |
| a_lists.md:88 | 81 | S-B / 170 | 170 164.2 1.04 0.2994 |
| a_lists.md:89 | 82 | H-B / 85 | 85 64.0 1.33 0.0020 |
| a_lists.md:90 | 83 | B-B (exploratory) / 67 | 67 73.8 0.91 0.8323 |
| a_lists.md:96 | 89 | - a3: exploratory, not supported (ZL: S-B O/E 1.10 p 0.0459, | 1.10 0.0459 1.45 1.04 0.2994 1.33 |
| a1p_lists.md:3 | 3 | Controls replaced after T385a1 failed; rule posted in nmoinv | 29 3 40 1 2 5 .40 2 5 +5 500 |
| a1p_lists.md:7 | 7 | Text / Types tested | 2 5 |
| a1p_lists.md:9 | 9 | Control +: planted list, 50% of paragraphs / 13 | 50 13 1054 2 5 0.93 +32.4 1 0.03 0.19 1054 2 5 0.93 +32.4 1 0.03 0.19 |
| a1p_lists.md:10 | 10 | Power: planted list, 25% / 13 | 25 13 603 2 5 0.91 +24.3 1 0.02 0.19 603 2 5 0.91 +24.3 1 0.02 0.19 |
| a1p_lists.md:11 | 11 | Power: planted list, 10% / 13 | 10 13 274 2 5 0.82 +13.7 1 0.05 0.18 274 2 5 0.82 +13.7 1 0.05 0.18 |
| a1p_lists.md:12 | 12 | Control -: Latin Bible poured into S-B / 14 | 14 487 2 5 0.34 +1.5 1 0.00 0.10 |
| a1p_lists.md:13 | 13 | Control -: German Bible poured into S-B / 25 | 25 100 2 5 0.42 +3.6 1 0.02 0.09 |
| a1p_lists.md:14 | 14 | Control -: Apicius poured into S-B / 4 | 4 35 2 5 0.20 -0.5 1 0.00 0.06 |
| a1p_lists.md:15 | 15 | Voynich S-B (recipes) / 13 | 13 43 2 5 0.30 +2.0 1 0.02 0.06 |
| a1p_lists.md:16 | 16 | Exploratory: Voynich H-B / 5 | 5 20 2 5 0.30 +1.3 1 0.15 0.05 |
| a1p_lists.md:17 | 17 | Exploratory: Voynich B-B / 9 | 9 58 2 5 0.26 +2.7 1 0.09 0.04 |
| a1p_lists.md:19 | 19 | - Controls: positive pass; negatives pass. Power: 25% flagge | 25 10 |
| a1p_lists.md:23 | 23 | Text / Types tested | 2 5 |
| a1p_lists.md:25 | 25 | Control +: planted list, 50% of paragraphs / 10 | 50 10 1192 2 5 0.93 +32.7 1 0.03 0.19 1192 2 5 0.93 +32.7 1 0.03 0.19 |
| a1p_lists.md:26 | 26 | Power: planted list, 25% / 10 | 25 10 616 2 5 0.90 +23.6 1 0.04 0.19 616 2 5 0.90 +23.6 1 0.04 0.19 |
| a1p_lists.md:27 | 27 | Power: planted list, 10% / 10 | 10 10 222 2 5 0.80 +12.4 1 0.05 0.17 222 2 5 0.80 +12.4 1 0.05 0.17 |
| a1p_lists.md:28 | 28 | Control -: Latin Bible poured into S-B / 14 | 14 487 2 5 0.33 +0.6 1 0.00 0.10 |
| a1p_lists.md:29 | 29 | Control -: German Bible poured into S-B / 25 | 25 90 2 5 0.43 +3.8 1 0.02 0.09 |
| a1p_lists.md:30 | 30 | Control -: Apicius poured into S-B / 4 | 4 39 2 5 0.18 -0.9 1 0.00 0.06 |
| a1p_lists.md:31 | 31 | Voynich S-B (recipes) / 10 | 10 42 2 5 0.29 +1.7 1 0.02 0.05 |
| a1p_lists.md:32 | 32 | Exploratory: Voynich H-B / 4 | 4 37 2 5 0.32 +1.6 1 0.03 0.07 |
| a1p_lists.md:33 | 33 | Exploratory: Voynich B-B / 8 | 8 65 2 5 0.28 +3.1 1 0.08 0.04 |
| a1p_lists.md:35 | 35 | - Controls: positive pass; negatives pass. Power: 25% flagge | 25 10 |
| ax_minims.md:7 | 7 | S-B / 1,580 | 1,580 1,448 23 0.016 |
| ax_minims.md:8 | 8 | H-A / 942 | 942 896 15 0.017 |
| ax_minims.md:9 | 9 | B-B / 633 | 633 602 12 0.020 |
| ax_minims.md:10 | 10 | H-B / 382 | 382 347 5 0.014 |
| ax_minims.md:11 | 11 | T-B / 246 | 246 224 10 0.045 |
| ax_minims.md:12 | 12 | P-A / 187 | 187 164 5 0.030 |
| b_jars.md:3 | 3 | Rules fixed in nmoinvaz/voynich-log29 before the run. d = sh | 29 200 2000 1, 2 3, 4 9, 10 29, 30 3, 4, 5, 6, 7 |
| b_jars.md:14 | 7 | Pharma label types 226 (Lc + Lf), eligible (>= 1 token in th | 226 1 89 10,820, 3,447, 6,226, 18,168, 2,302 |
| b_jars.md:18 | 11 | Control +: S-B with half the label types inserted once, vs H | 89 0.642 0.697 -0.055 -0.016 -3.9 0.8270 0.1730 |
| b_jars.md:19 | 12 | Post hoc power row: every label type inserted once / 89 | 89 0.694 0.697 -0.003 -0.018 +1.5 0.3570 0.6430 |
| b_jars.md:20 | 13 | Post hoc power row: every label type inserted twice / 89 | 89 0.793 0.697 +0.097 -0.018 +11.4 0.0015 0.9985 |
| b_jars.md:21 | 14 | Voynich S-B vs H-B (with negative control: pharma-paragraph  | 89 0.559 0.697 -0.137 -0.018 -11.9 0.9990 0.0010 |
| b_jars.md:22 | 15 | Exploratory: S-B vs B-B / 89 | 89 0.643 0.573 +0.070 -0.034 +10.5 0.0095 0.9905 |
| b_jars.md:23 | 16 | Exploratory: container labels (Lc) only, S-B vs H-B / 3 | 3 0.333 0.667 -0.333 +0.000 -33.3 0.9675 0.0980 |
| b_jars.md:24 | 17 | Exploratory: fragment labels (Lf) only, S-B vs H-B / 88 | 88 0.552 0.693 -0.141 -0.014 -12.7 0.9990 0.0010 |
| b_jars.md:26 | 19 | - Negative control (pharma-paragraph pseudo-labels, 200 matc | 200 89 -1.8 0.6705 0.01 0.990 |
| b_jars.md:31 | 24 | Pharma label types 226 (Lc + Lf), eligible (>= 1 token in th | 226 1 92 10,673, 3,432, 6,227, 18,024, 2,282 |
| b_jars.md:35 | 28 | Control +: S-B with half the label types inserted once, vs H | 92 0.623 0.707 -0.084 -0.013 -7.1 0.9735 0.0270 |
| b_jars.md:36 | 29 | Post hoc power row: every label type inserted once / 92 | 92 0.702 0.707 -0.005 -0.013 +0.8 0.4215 0.5790 |
| b_jars.md:37 | 30 | Post hoc power row: every label type inserted twice / 92 | 92 0.792 0.707 +0.085 -0.013 +9.9 0.0050 0.9950 |
| b_jars.md:38 | 31 | Voynich S-B vs H-B (with negative control: pharma-paragraph  | 92 0.561 0.707 -0.146 -0.011 -13.5 0.9995 0.0005 |
| b_jars.md:39 | 32 | Exploratory: S-B vs B-B / 92 | 92 0.650 0.587 +0.063 -0.035 +9.8 0.0160 0.9840 |
| b_jars.md:40 | 33 | Exploratory: container labels (Lc) only, S-B vs H-B / 5 | 5 0.599 1.000 -0.401 +0.026 -42.7 0.9935 0.0075 |
| b_jars.md:41 | 34 | Exploratory: fragment labels (Lf) only, S-B vs H-B / 90 | 90 0.553 0.700 -0.147 -0.012 -13.5 0.9995 0.0005 |
| b_jars.md:43 | 36 | - Negative control (pharma-paragraph pseudo-labels, 200 matc | 200 92 -0.5 0.5465 0.00 0.995 |
| b_jars.md:48 | 41 | - control-failed (ZL: refuted, effect -11.9 points, p 0.9990 | -11.9 0.9990 -13.5 0.9995 |
| bp_jars.md:7 | 7 | ZL / count x length (as T385b) | 89 0.553 0.697 -0.143 -0.017 -12.6 0.0005 0.42 0.49 |
| bp_jars.md:8 | 8 | ZL / count x length x herbal-A share | 89 0.557 0.697 -0.140 -0.022 -11.8 0.0015 0.42 0.49 |
| bp_jars.md:9 | 9 | IT2a / count x length (as T385b) | 92 0.564 0.707 -0.142 -0.011 -13.1 0.0000 0.43 0.49 |
| bp_jars.md:10 | 10 | IT2a / count x length x herbal-A share | 92 0.563 0.707 -0.144 -0.001 -14.3 0.0000 0.43 0.49 |
| bp_jars.md:12 | 12 | - Rule: label-specific herbal lean if the effect under the e | -10 .01 |
| bp_jars.md:13 | 13 | - Outcome (exploratory): label-specific lean (ZL: -11.8 poin | -11.8 0.0015 -14.3 0.0000 |
| bx_list.md:3 | 3 | Eligible label types (>= 1 token in the rest), sorted by her | 1 |
| bx_list.md:7 | 7 | dar / f99r Lf, f99v Lf | 172 22 49 43 5 4 4 4 |
| bx_list.md:8 | 8 | dy / f89r2 Lf | 181 14 38 11 9 3 3 3 |
| bx_list.md:9 | 9 | okar / f99r Lf | 44 4 33 41 4 4 3 3 |
| bx_list.md:10 | 10 | okaiin / f88v Lf, f89r1 Lf | 72 4 31 97 4 4 3 3 |
| bx_list.md:11 | 11 | y / f99r Lf | 147 6 30 74 5 3 3 2 |
| bx_list.md:12 | 12 | otar / f88v Lf | 46 1 20 59 4 2 2 2 |
| bx_list.md:13 | 13 | oky / f99r Lf | 56 5 19 11 3 3 2 2 |
| bx_list.md:14 | 14 | okain / f89r2 Lc | 53 0 15 68 3 2 2 1 |
| bx_list.md:15 | 15 | otal / f99v Lf | 55 3 15 52 2 2 1 1 |
| bx_list.md:16 | 16 | chody / f89v2 Lf | 39 11 15 22 2 2 1 1 |
| bx_list.md:17 | 17 | dam / f99r Lf | 49 9 15 11 3 2 2 2 |
| bx_list.md:18 | 18 | cheody / f89r2 Lf | 17 18 14 33 3 2 2 1 |
| bx_list.md:19 | 19 | shol / f89r2 Lf | 137 7 13 22 4 3 1 1 |
| bx_list.md:20 | 20 | okam / f89v2 Lf | 7 0 13 9 2 1 1 1 |
| bx_list.md:21 | 21 | ain / f99r Lf | 34 6 12 56 2 2 1 1 |
| bx_list.md:22 | 22 | chol / f89r1 Lf | 262 43 10 63 2 2 1 1 |
| bx_list.md:23 | 23 | am / f88r Lf | 33 2 10 28 2 2 1 1 |
| bx_list.md:24 | 24 | chy / f99v Lf | 120 5 10 12 1 1 1 1 |
| bx_list.md:25 | 25 | r / f99r Lf | 78 13 8 40 1 1 1 1 |
| bx_list.md:26 | 26 | olaiin / f89v1 Lf | 12 9 8 13 1 1 1 1 |
| bx_list.md:27 | 27 | okeody / f102v1 Lf | 8 5 7 5 1 1 1 1 |
| bx_list.md:28 | 28 | char / f100r Lf | 38 0 6 32 2 1 1 1 |
| bx_list.md:29 | 29 | chor / f102v2 Lf, f99v Lf | 163 23 6 16 1 1 1 1 |
| bx_list.md:30 | 30 | oteol / f100r Lf | 10 5 6 9 1 1 1 1 |
| bx_list.md:31 | 31 | sar / f100r Lf | 38 5 5 21 1 1 1 1 |
| bx_list.md:32 | 32 | cheor / f102v2 Lf | 45 20 5 12 2 1 1 1 |
| bx_list.md:33 | 33 | otor / f88r Lf, f99v Lf | 19 0 5 8 2 1 1 1 |
| bx_list.md:34 | 34 | oldy / f99v Lf | 16 5 5 2 1 1 1 1 |
| bx_list.md:35 | 35 | sheol / f89v2 Lf | 56 19 4 25 2 1 1 |
| bx_list.md:36 | 36 | olky / f99v Lf | 15 0 4 1 2 1 1 |
| bx_list.md:37 | 37 | dchdy / f100v Lf | 3 0 4 0 1 1 1 1 |
| bx_list.md:38 | 38 | ches / f89r1 Lf | 15 2 3 12 1 1 1 |
| bx_list.md:39 | 39 | okol / f101v Lf, f102v2 Lf, f88r Lf, f89r2 Lf | 35 17 3 8 1 1 1 |
| bx_list.md:40 | 40 | dary / f88r Lf | 10 0 3 4 2 1 |
| bx_list.md:41 | 41 | choky / f99r Lf | 24 5 3 3 1 1 1 |
| bx_list.md:42 | 42 | oldar / f88r Lf | 3 0 3 0 2 1 |
| bx_list.md:43 | 43 | chos / f100v Lf | 16 8 2 11 1 1 |
| bx_list.md:44 | 44 | ary / f99v Lf | 9 1 2 6 1 1 |
| bx_list.md:45 | 45 | os / f102v2 Lf | 14 4 2 4 1 1 |
| bx_list.md:46 | 46 | okary / f99r Lf | 2 0 2 2 1 1 |
| bx_list.md:47 | 47 | okor / f99r Lf | 17 8 2 2 1 1 |
| bx_list.md:48 | 48 | ykchdy / f100v Lf | 2 1 2 1 1 1 |
| bx_list.md:49 | 49 | okeos / f102v2 Lf | 1 1 2 0 1 1 |
| bx_list.md:50 | 50 | oldam / f89r1 Lf | 1 1 2 0 1 1 |
| bx_list.md:51 | 51 | otol / f101v Lf | 48 6 1 10 1 |
| bx_list.md:52 | 52 | arody / f88v Lf | 2 1 1 7 1 |
| bx_list.md:53 | 53 | oram / f88r Lf | 4 0 1 4 1 |
| bx_list.md:54 | 54 | arol / f99v Lf | 3 0 1 3 1 |
| bx_list.md:55 | 55 | cheocthy / f88v Lf | 1 0 1 2 1 |
| bx_list.md:56 | 56 | orol / f100r Lf | 7 0 1 2 1 |
| bx_list.md:57 | 57 | otaly / f88r Lf, f99v Lf | 6 0 1 2 1 |
| bx_list.md:58 | 58 | odor / f101v Lf | 3 2 1 1 1 |
| bx_list.md:59 | 59 | osain / f102v2 Lf | 1 0 1 1 1 |
| bx_list.md:60 | 60 | otoly / f101v Lf | 2 0 1 1 1 |
| bx_list.md:61 | 61 | sarol / f102v2 Lf | 1 0 1 1 1 |
| bx_list.md:62 | 62 | dan / f89r1 Lf | 15 0 1 0 1 |
| bx_list.md:63 | 63 | doly / f89r2 Lf | 1 1 1 0 1 |
| bx_list.md:64 | 64 | okody / f102v2 Lf | 1 3 1 0 1 |
| bx_list.md:65 | 65 | otaldy / f101v Lf, f88r Lc | 3 0 1 0 1 |
| bx_list.md:66 | 66 | otoldy / f89r1 Lf, f99r Lf, f99v Lf | 5 0 1 0 1 |
| bx_list.md:67 | 67 | sary / f99v Lf | 5 0 1 0 1 |
| bx_list.md:68 | 68 | ytal / f101v Lf | 12 0 1 0 1 |
| bx_list.md:69 | 69 | otair / f89v2 Lf | 4 0 0 18 |
| bx_list.md:70 | 70 | opchy / f102v2 Lf | 7 0 0 6 |
| bx_list.md:71 | 71 | orar / f101v Lf | 2 1 0 4 |
| bx_list.md:72 | 72 | okechy / f99v Lf | 1 0 0 3 |
| bx_list.md:73 | 73 | otarar / f101v Lf | 1 0 0 3 |
| bx_list.md:74 | 74 | oror / f102v2 Lf | 3 0 0 2 |
| bx_list.md:75 | 75 | otaram / f89v2 Lf | 1 0 0 2 |
| bx_list.md:76 | 76 | chokam / f89v2 Lf | 1 0 0 1 |
| bx_list.md:77 | 77 | chols / f100v Lf | 2 0 0 1 |
| bx_list.md:78 | 78 | chtchy / f89v2 Lf | 2 0 0 1 |
| bx_list.md:79 | 79 | cpheor / f88v Lf | 2 0 0 1 |
| bx_list.md:80 | 80 | opchor / f100v Lf | 3 0 0 1 |
| bx_list.md:81 | 81 | opol / f89v1 Lf | 1 0 0 1 |
| bx_list.md:82 | 82 | otchar / f89v1 Lf | 4 0 0 1 |
| bx_list.md:83 | 83 | darar / f99r Lf | 1 0 0 0 |
| bx_list.md:84 | 84 | okcheor / f100v Lf | 1 0 0 0 |
| bx_list.md:85 | 85 | okeoly / f99r Lf | 1 2 0 0 |
| bx_list.md:86 | 86 | okos / f99r Lf | 2 0 0 0 |
| bx_list.md:87 | 87 | olsy / f99v Lf | 1 0 0 0 |
| bx_list.md:88 | 88 | opaldaiin / f89v1 Lf | 1 0 0 0 |
| bx_list.md:89 | 89 | osal / f88r Lf | 2 0 0 0 |
| bx_list.md:90 | 90 | otalam / f99r Lf | 1 0 0 0 |
| bx_list.md:91 | 91 | otory / f102v2 Lf, f89v2 Lc | 1 0 0 0 |
| bx_list.md:92 | 92 | sodar / f89r2 Lf | 3 0 0 0 |
| bx_list.md:93 | 93 | sory / f99r Lf | 1 0 0 0 |
| bx_list.md:94 | 94 | tolchd / f100v Lf | 1 0 0 0 |
| bx_list.md:95 | 95 | ytchol / f100v Lf | 4 0 0 0 |
| bx_otherlabels.md:7 | 7 | ZL / pharma (Lc, Lf) | 226 89 0.554 0.697 -12.5 0.9985 0.0015 |
| bx_otherlabels.md:8 | 8 | ZL / zodiac (Z) | 278 114 0.617 0.702 -7.3 0.9815 0.0185 |
| bx_otherlabels.md:9 | 9 | ZL / astro and cosmo (A, C) | 186 95 0.563 0.716 -14.3 1.0000 0.0000 |
| bx_otherlabels.md:10 | 10 | ZL / bath (B) | 112 69 0.642 0.768 -12.3 0.9980 0.0020 |
| bx_otherlabels.md:11 | 11 | ZL / text pages (T) | 37 24 0.630 0.750 -8.2 0.8800 0.1210 |
| bx_otherlabels.md:12 | 12 | IT2a / pharma (Lc, Lf) | 226 92 0.563 0.707 -13.2 0.9995 0.0005 |
| bx_otherlabels.md:13 | 13 | IT2a / zodiac (Z) | 293 128 0.629 0.672 -3.8 0.8470 0.1530 |
| bx_otherlabels.md:14 | 14 | IT2a / astro and cosmo (A, C) | 183 83 0.566 0.675 -8.3 0.9800 0.0205 |
| bx_otherlabels.md:15 | 15 | IT2a / bath (B) | 114 70 0.658 0.814 -15.2 1.0000 0.0000 |
| bx_otherlabels.md:16 | 16 | IT2a / text pages (T) | 33 15 0.661 0.733 -1.1 0.5490 0.4520 |
| c_codenames.md:3 | 3 | Rules fixed in nmoinvaz/voynich-log29 before the run. Mid-li | 29 20 50 200 2000 20 1 |
| c_codenames.md:12 | 5 | Transcription / Text | 0 0 |
| c_codenames.md:14 | 7 | ZL / Control: 232 nulls at random gaps, all pages | 232 434 1084 82 1.95 1.26 +0.69 0.0050 0.9955 |
| c_codenames.md:15 | 8 | ZL / Control: 232 names on 16 pages (20%) | 232 16 20 442 1100 82 2.41 1.22 +1.15 0.0005 1.0000 |
| c_codenames.md:16 | 9 | ZL / Voynich B | 404 1008 82 2.33 1.28 +1.05 0.0010 0.9995 |
| c_codenames.md:17 | 10 | IT2a / Control: 230 nulls at random gaps, all pages | 230 442 1105 82 2.44 1.34 +1.11 0.0005 1.0000 |
| c_codenames.md:18 | 11 | IT2a / Control: 230 names on 16 pages (20%) | 230 16 20 446 1113 82 2.85 1.34 +1.50 0.0005 1.0000 |
| c_codenames.md:19 | 12 | IT2a / Voynich B | 412 1029 82 2.86 1.34 +1.52 0.0005 1.0000 |
| c_codenames.md:21 | 14 | - Rule: name-like if Delta > 0 with p < .01; null-like if De | 0 .01 0 .01 |
| c_codenames.md:27 | 20 | Transcription / Section | 1,000 1,000 |
| c_codenames.md:29 | 22 | ZL / B | 4,750 65 195 13.7 41.1 |
| c_codenames.md:30 | 23 | ZL / C | 303 8 17 26.4 56.1 |
| c_codenames.md:31 | 24 | ZL / H | 2,693 78 147 29.0 54.6 |
| c_codenames.md:32 | 25 | ZL / S | 8,653 222 559 25.7 64.6 |
| c_codenames.md:33 | 26 | ZL / T | 1,679 31 90 18.5 53.6 |
| c_codenames.md:34 | 27 | IT2a / B | 4,751 55 192 11.6 40.4 |
| c_codenames.md:35 | 28 | IT2a / C | 306 5 16 16.3 52.3 |
| c_codenames.md:36 | 29 | IT2a / H | 2,678 91 159 34.0 59.4 |
| c_codenames.md:37 | 30 | IT2a / S | 8,508 229 566 26.9 66.5 |
| c_codenames.md:38 | 31 | IT2a / T | 1,638 32 96 19.5 58.6 |
| c_codenames.md:40 | 33 | Mean relative position inside the line's middle words (0 = s | 0 1 0.471 0.504 0.486 0.509 |
| cp_codenames.md:3 | 3 | Controls replaced after T385c failed; rule posted in nmoinva | 29 2 4 1000 |
| cp_codenames.md:7 | 5 | Transcription / Text | 0 |
| cp_codenames.md:9 | 7 | ZL / Control: 232 nulls at random gaps, all pages | 232 2170 1748 +0.69 -0.03 +0.72 0.0879 |
| cp_codenames.md:10 | 8 | ZL / Control: 232 names on 16 pages (20%) | 232 16 20 2201 1735 +1.17 +0.00 +1.17 0.0330 |
| cp_codenames.md:11 | 9 | ZL / Voynich B | 2020 1712 +1.04 +0.05 +0.99 0.0400 |
| cp_codenames.md:12 | 10 | IT2a / Control: 230 nulls at random gaps, all pages | 230 2210 1788 +1.12 -0.14 +1.26 0.0280 |
| cp_codenames.md:13 | 11 | IT2a / Control: 230 names on 16 pages (20%) | 230 16 20 2227 1793 +1.51 -0.00 +1.51 0.0270 |
| cp_codenames.md:14 | 12 | IT2a / Voynich B | 2059 1759 +1.52 -0.03 +1.55 0.0130 |
| cp_codenames.md:16 | 14 | - Rule: name-like if D > 0 with p < .01; not name-like if p  | 0 .01 .05 20 |
| cx_explore.md:3 | 3 | Delta per class as in T385c' (200 low subsamples). Tokens sc | 200 |
| cx_explore.md:7 | 7 | ZL / all | 2020 +1.05 +0.04 0.38 |
| cx_explore.md:8 | 8 | ZL / first lines dropped | 1261 +0.32 +0.30 0.00 |
| cx_explore.md:9 | 9 | ZL / first lines only | 759 +0.82 -0.14 1.00 |
| cx_explore.md:10 | 10 | ZL / S pages | 1102 +1.56 +0.02 0.44 |
| cx_explore.md:11 | 11 | ZL / non-S pages | 918 +0.99 +0.19 0.30 |
| cx_explore.md:12 | 12 | IT2a / all | 2059 +1.53 +0.00 0.37 |
| cx_explore.md:13 | 13 | IT2a / first lines dropped | 1290 +0.95 +0.41 0.00 |
| cx_explore.md:14 | 14 | IT2a / first lines only | 769 +0.57 +0.02 1.00 |
| cx_explore.md:15 | 15 | IT2a / S pages | 1114 +1.26 -0.08 0.44 |
| cx_explore.md:16 | 16 | IT2a / non-S pages | 945 +1.82 +0.23 0.30 |
