# T1316: independent recount of T407

**Verdict: refuted under the fixed rule, on one value.** 44 of 45 checks match. The failure looks
like shuffle noise against a tolerance set too tight. The tolerance is unchanged.

T407's conclusion is not affected. D is near zero and both A+B intervals include 0, so the task
rule gives "not units" in the recount too.

## Failing case

`results/t407/t407.md:14`, IT2a Currier B, same-line obs/exp.

| Value | obs/exp |
|---|---:|
| T407 | 1.147 |
| Recount, 100 draws | 1.13775 |
| Recount, 20,000 draws (exploratory) | 1.14204 |
| Tolerance (3 SE + 0.0005) | 0.00766 |
| Difference | 0.00925 |

The observed count is 1610. A 100-draw value has sd 0.0028 around 1.1420. T407's value is 1.8 sd
above it and the recount's is 1.5 sd below (`explore.txt`).

The tolerance is 3 SE of one run, but the two values are independent runs. Their difference has
sqrt(2) times that spread, so each draw-based value had about a 3% chance of failing by noise.

## Main values, under the reviewed code's convention

| Row | Value | T407 | Recount |
|---|---|---:|---:|
| ZL A+B | paragraphs | 711 | 711 |
| ZL A+B | same line obs/exp | 1.158 | 1.155 |
| ZL A+B | across break obs/exp | 1.131 | 1.128 |
| ZL A+B | D | +0.024 | +0.024 |
| ZL A+B | 95% CI | -0.025 to +0.070 | -0.029 to +0.080 |
| IT A+B | paragraphs | 717 | 717 |
| IT A+B | D | +0.019 | +0.022 |
| IT A+B | 95% CI | -0.033 to +0.075 | -0.034 to +0.082 |

All six paragraph counts match exactly. All values are in `checks.csv`.

## Order of work

1. `plan.md` committed and pushed (`6f945493`).
2. Blind first pass committed and pushed (`44ed25b6`), output in `first_pass.json`. It used that
   commit's version of `scripts/t1316_recount.py`. It also gave D near zero and "not units".
3. Then read `scripts/t407_line_unit.py`, `lines` in `scripts/t328_gap_junction.py`, and the glyph
   pattern in `scripts/vx.py` and `scripts/song_check.py`. No T190 file was needed.

## What ran

Python 3.14, standard library, `nice -n 10`, one process at a time, data in
`~/Source/voynich-log/dl/ivtff`.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1316_recount.py` (at `44ed25b6`) | 0 |
| `python3.14 -I -B scripts/t1316_checks.py`, twice, outputs identical | 0, 0 |
| `python3.14 -I -B scripts/t1316_explore.py` | 0 |
| `scripts/t407_line_unit.py`, output to scratch (exploratory) | 0 |

The last run reproduces `results/t407/t407.md` byte for byte. Latin and planted rows were not
checked.

## Unstated steps

Effects are in `unstated.csv`. The steps where the first pass differed from the code:

1. Words holding `?`, `@nnn;` or an apostrophe are dropped before line edges are set.
2. One edit is counted on glyph units (`cth ckh cph cfh ch sh`), not characters.
3. An `@` locator opens a paragraph, as `<%>` does.
4. `<~>` does not separate words.
5. Lines outside `<%>...<$>` are kept and paragraphs are not closed at a page change.
6. The rosettes foldout (`fRos`, Currier B) is left out.
7. The interval takes sorted bootstrap values 12 and 486.

The report also does not state the 500 bootstraps, the two-line minimum for a paragraph, or that
reading distance counts edge words. The first pass had guessed the last two as the code does.

## Text slips

None found in `results/t407/t407.md`, T407's task row or F431.
