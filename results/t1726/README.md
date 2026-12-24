# T1726: independent recount of T1584 (Spearman tied-rank check)

**Verdict: supported.** All 124 checks of checks.csv pass, and the 21 stream-rho rows of conv.csv pass.
No call crosses its bar under average ranks. Two limits are listed below. They narrow what was
independently rebuilt, and they do not change the outcome.

## What was done

| Stage | What | Result |
|---|---|---|
| A, blind (before any script was read) | Own stream-rho code from the T1572 and T1584 reports (blind.csv) | 7 pass, 14 fail, 1 cannot run. The reports omit conventions (unstated.csv), so the blind numbers differ: A +.66 against +.46 |
| B, producers | Nine producers run unedited under my wrapper, original and average rank, logged and committed loader, hash seeds 0 to 4 (180 runs) | 124 checks pass (checks.csv), 0 fail |
| A2, after reading | The stream-rho code redone with the reviewed code's conventions (conv.csv) | 21 pass, 0 fail: units 11,232 / 23,039 (logged) and 11,194 / 22,996 (committed) exact |

The blind failures are a plan defect, not a failing check: T1572's plan says "EVA letters", but the code
uses glyph units (cth, ckh, cph, cfh, ch, sh), keeps only `[a-z]+` words and cuts Timm into 8-word
lines. Table: unstated.csv.

## Controls (reported before the manuscript rows)

| Control | Result |
|---|---|
| Hand case x=[1,2,3,4], y=[1,1,2,2] | first-seen +1.0000, average +0.8944 (hand value 4/sqrt(20) = 0.8944) |
| No ties y=[1,3,2,4] | both +0.8000 |
| Word-shuffled Latin (seed 1) | +0.12. Expected near 0. It sits at the language level (+.09), so it does not separate stream from non-stream text |
| Swap in the wrapper | same-seed output differs under the two ranks where ties exist, and is identical where none do (T063, T077, T086/T087 under the logged loader) |

## Reproduction with the original rank (logged loader)

All nine producers match results/t063.md, t066.md, t075.md, t076.md, t077.md, t086_087.md, t091.md,
t095_100.md and t101_104.md byte for byte (checks.csv, rows "== results/...").

## Calls

calls.csv has every call for both loaders, both ranks, and for T075 and T076 both a signed and an absolute reading of
the .2 bar. No row differs from the logged call.

| Finding | Producer | Logged call | Call, average rank |
|---|---|---|---|
| F056 | T063 | undecided | undecided |
| F062 | T066 | supported | supported |
| F073 | T075 | control-failed | control-failed |
| F074 | T076 | control-failed | control-failed |
| F075 | T077 | control-failed | control-failed |
| F085 | T087 | refuted | refuted |
| F088 | T091 | refuted | refuted |
| F094 | T097 | supported | supported |
| F100 | T103 | supported | supported |

## Values that move, as T1584 states them (logged loader)

| Quantity | Original | Average | T1584 |
|---|---:|---:|---|
| F062 Voynich A | +.46 | +.47 | match |
| F062 Timm | +.12 | +.16 | match |
| F062 Vietnamese (language low end) | -.18 | -.06 | match |
| F073 positive control difference | -.04 | +.05 | match |
| F073 Voynich A / B difference | -.03 / +.06 | -.06 / -.07 | match |
| F073 negative control difference | -1.54 | -.89 | match |
| F074 positive control difference | -.61 | -.03 | match |
| F074 Voynich A / B difference | -.24 / -.75 | -.09 / -.42 | match |
| F074 negative control difference | -1.63 | undefined (all counts tied) | match |
| F088 partial rho / p | +.13 / .854 | +.14 / .868 | match; both p from the producer's fixed seed |
| F094 chant neume | +.86 | +.87 | match |
| F100 T103 Latin syllables | +.14 | +.25 | match |

The T103 value crosses the .15 line, as T1584 says. The call stays, because the random re-cut (+.99)
alone reaches the .40 bar.

## Committed loader (letters inside braces kept), beside the logged one

T066: A +.45 to +.47, B +.62, Timm +.12 to +.16, Vietnamese -.18 to -.06. T063 B p .157 against .163
(inside the draw tolerance of .045). All nine calls equal the logged ones. These decide nothing.

## Hash seeds

Five seeds per producer, loader and rank give one distinct output each (runs.csv, 36 groups).

## Limits

1. Chant rows were run through the producers, which read the committed cache results/mx_chants.json.
   dl/cantus is absent on this sprite, so the 1,659-chant sample was not rebuilt from the Cantus export.
2. Only the stream rho (F062, F094 rows for Voynich, Timm and five languages) was written from scratch.
   The other producers were run, not re-implemented. Their reproduction rests on matching results/*.md.
3. The plan and this folder are not committed or pushed (no credentials on this sprite).
4. Before the counts I also read the F062, F094, F1651, F1661 rows and the T063 and T097 rows, beyond
   "the T1584 and T1572 rows only". The F062 row gave the language values and the 8-word Timm cut.

## Text slips

- results/t1584/README.md names Python 3.14.7; this run used 3.14.4. Outputs agree.
- results/t1572/plan.md step 4 says glyphs are EVA letters; the code uses glyph units.

## Commands

Run from `~/v/vr`, Python 3.14 stdlib, 2 processes at nice 10; total 4 min 30 s for stage B.

| Command | Exit |
|---|---:|
| `python3 -I -B scripts/t1726_blind.py DL TIMM results/t1726` (blind) | 0 |
| `python3 -I -B scripts/t1726_blind_judge.py results/t1726` | 0 |
| `python3.14 -B -s scripts/t1726_all.py . DL results/t1726` (180 runs of `t1726_run.py`, all exit 0, runs.csv) | 0 |
| `python3.14 -B -s scripts/t1726_rows.py results/t1726 results` | 0 |
| `python3 -I -B scripts/t1726_conv.py DL TIMM results/t1726`; `t1726_blind_judge.py results/t1726 conv` | 0 |

Rerun of rows, blind and conv outputs: checks.csv, calls.csv, blind*, conv* byte-identical over two more runs.
Timm path: voynich_phase6/data/timm_generated_text.txt of the research archive.
