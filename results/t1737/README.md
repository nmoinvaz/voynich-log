# T1737: recount of T434b

## Verdict: supported

All 154 deciding values match and the gate and the call follow. The 1,206 compared values match too (`checks.csv`, `check.log`). Counts include values repeated across the report files.

The positive control passes in ZL and IT2a on all 20 seeds: both fit pours' CI lower bounds exceed both threshold pours' upper bounds. The call is "supported" on all 20 seeds.

| Value | T434b | Recount (seed 0) |
|---|---|---|
| ZL lines | 2323 | 2323 |
| ZL F (95% CI) | .218 (.178 to .262) | .218 (.180 to .262) |
| IT2a lines | 2465 | 2465 |
| IT2a F (95% CI) | .179 (.131 to .242) | .179 (.130 to .242) |
| Fit pours, mean F, ZL | .119 | .126 |
| Bar, ZL / IT2a | .073 / .071 | .079 / .071 |
| F by hand 1 / 2 / 3, ZL | .17 / .25 / .25 | .17 / .25 / .25 |
| F by hand 1 / 2 / 3, IT2a | .16 / .23 / .17 | .16 / .23 / .17 |
| F without line-final m, ZL / IT2a | .214 / .175 | .214 / .175 |

The hand and m claims are repeated in F495 and the issue's hypothesis. summary.md files them as exploratory, so they are compared, not deciding. They reproduce.

## How to read the match

- Line rules and pour rules were taken from the reviewed code. The report does not state them (`unstated.csv`).
- Pour values depend on random draws. The tolerance on a pour F is about .02 to .04, so those rows are a loose test. The Voynich F and line counts are exact.
- plan.md says both that line counts are exact and that "every pour value" is draw-based. Pour line counts were judged as draw-based, since they depend on the draws. Read as exact, several pour line counts would differ by a few lines.
- Over 20 seeds the ZL Naibbe and Timm fit F average .122 and .124 against the report's .118 and .119. Both reported values lie inside the seed range.

## Blind first pass

`blind.txt`, committed before the T434b code was read, used a looser line set (3315 ZL lines). It gave F .187 (ZL) and .155 (IT2a) against bars .070 and .065, so the call was already "supported". Its values would not match the report's.

The reviewed rules that move the Voynich F most (`unstated_effects.tsv`, ZL):

| Change to the reviewed rule | Lines | F |
|---|---|---|
| none | 2323 | .218 |
| keep lines with a drawing gap | 2868 | .185 |
| keep lines with a token outside a-z | 2557 | .174 |
| allow 1-word lines | 2329 | .214 |

## Exploratory, after the results

The reviewed script t434b_last_word_fill.py, run unchanged on the archive at 816e49d8, rewrites results/t434/t434b.md byte for byte (exit 0).

## Text slips

1. findings.csv line 496 (F495): "fit pours .12, bar .073" and "hands .17/.25/.25" are ZL values without the label. IT2a gives .115, .071 and .16/.23/.17.
2. results/t434/t434b.md line 3: the statistic's line rules (P0 lines, no drawing gap, all tokens a-z, at least 3 words) and the fit pour's 5-spelling rule appear only in the script's docstring.
3. results/t434/t434b.md lines 7, 27, 36 and 56: in "Line-final shortening" a negative number means shorter last words, the reverse of what the header suggests.

## Runs

Python standard library, one process under `nice -n 10`. `<arch>` is the voynich-research checkout at 816e49d8 and `<scratch>` a temporary folder.

| Command | Exit |
|---|---|
| `python3 -B scripts/t1737_blind.py ~/Source/voynich-log/dl/ivtff <arch> ~/Source/voynich-log/dl` | 0 |
| `python3 -B scripts/t1737_count.py ~/Source/voynich-log/dl/ivtff <arch> ~/Source/voynich-log/dl SEED` for seeds 0 to 19 | 0 |
| the same at seed 0 under PYTHONHASHSEED 0 to 4 | 0, all identical to the first seed 0 run |
| `python3 -B scripts/t1737_check.py <scratch> results` | 0 |
| `python3 -B scripts/t1737_unstated.py ~/Source/voynich-log/dl/ivtff` | 0 |

The blind, check and unstated outputs were each produced twice and compared with `cmp`: identical. `recount_seed0.tsv` holds the seed 0 values.
