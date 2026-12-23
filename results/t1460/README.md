# T1460: recount of T413a (issue #1063)

## Verdict: supported

T413a's numbers follow from its rules. Under the reviewed code's conventions, all 281 numbers in
`t413a.md`, `t413a2.md` and F437 match at the printed digits. The 111 deciding checks pass. Both
control outcomes, both per-transcription calls and `control-failed` follow (`checks.csv`).

The match needs the reviewed code's choices. The report leaves most of them unstated
(`unstated.csv`), and the blind pass did not reproduce its numbers.

## Limits of the finding

1. **The control failure depends on how the Latin control was built.**

   | Latin control | 25% plant R (CI) | Seeds where the plant passes |
   |---|---|---:|
   | Reviewed code | 0.76 (0.55-1.12) | 0 of 40 |
   | Code, labels drawn as running tokens (seed 0) | 1.08 (0.91-1.29) | 9 of 40 |
   | Blind pass, several choices differ | 1.38 (1.17-1.56) | not swept |

   The blind construction passes both controls and would have scored the Voynich. Neither
   transcription comes out supported there: ZL R 0.98 (0.74-1.42), IT2a R 0.84 (0.68-1.05).

2. **"Latin words are 3x more page-bound" holds for the words the code matched.** Its L_txt of 3.2
   comes from text words matched to label types with 2-20 tokens. With token-drawn labels it is
   1.50, and in the blind pass 1.34 (`findings.csv:438`).

3. **The IT2a `undecided` call is not stable.** It rests on R's upper end 1.23 against a bar of 1.2.
   17 of 40 other seeds give `refuted` (`sweep.csv`). The verdict stays `control-failed`.

4. **The page `fRos` is left out of ZL.** `headers()` at `scripts/anomaly_map.py:16` matches only
   `f<number><r|v>`. So `fRos` has no illustration type, and its 70 labels have no pool. They are
   70 of the "74 labels without a pool" at `results/t413a/t413a.md:10`. The other 4 are on pages
   with no running text (f65r, f116v).

   With the header restored (outside the rule, means over 40 seeds, `fros.csv`):

   | ZL A+B | As logged | With fRos |
   |---|---:|---:|
   | Labels | 436 | 506 |
   | L_lab | 1.09 | 1.17 |
   | L_txt | 0.99 | 1.09 |
   | R | 1.10 | 1.07 |

   The call stays `undecided`. IT2a has no `fRos` page id.

The filter to label types seen twice or more hides few named labels. Only 3 labels per
transcription have their single occurrence on their own page (`tally.csv`).

## Method

- `plan.md` was committed and pushed before any count. The blind counts (`blind.csv`) were pushed
  before any T413 script, log or `t413a2.md` was opened.
- `scripts/t1460_recount.py` then re-implements the code's conventions and random streams. It
  imports nothing from the repository. Its `sd` column is over 40 other seeds.
- Tolerances are those of `plan.md`: 4·sqrt(2)·sd plus half a digit for draw-based values.

## Data

| File | sha256 (first 16) |
|---|---|
| `dl/ivtff/ZL3b-n.txt` | bf5b6d4ac1e3a51b |
| `dl/ivtff/IT2a-n.txt` | 7f27a8b0feed8f6d |
| `dl/bible/Latin.xml` | 5bba9f75c06858a2 |

The two IVTFF files are identical to the copies the reviewed code reads.

## Commands

From the repository root, each run twice with byte-identical outputs. `DL` is
`~/Source/voynich-log/dl`, and each started as `nice -n 10 python3.14 -I -B`.

| Command | Exit codes |
|---|---|
| `scripts/t1460_blind.py DL <scratch>/blind.csv 20` | 0, 0 |
| `scripts/t1460_recount.py DL <scratch> 40` | 0, 0 |
| `scripts/t1460_checks.py` | 0, 0 |
| `scripts/t1460_fros.py DL results/t1460/fros.csv` | 0, 0 |

## Exposure

The coordinator reports that this runner read these in earlier tasks: `t709_spaces`, `t709_boot`,
`t646_explore`, `t646_run`, `t637_openings`, `t653_agreement`, `t659_final`, `t442_load`,
`t442_ivtff`, `t368_agreement`, `t362_square`, `t347_design_sweep`, `t325_oddity_screen`,
`t130_133` (`zl_lines`), `anomaly_map`, `mx`, `vx`, `scorecard`/`song_check`, the T413c code after
T1456's blind pass, and the handover notes for T1341 to T1436. `anomaly_map` is imported by T413a.

In this session none of those were opened before the blind push. A memory index loaded at the start
says that T1456 refuted one figure of F439. The blind pass has its own parser.
