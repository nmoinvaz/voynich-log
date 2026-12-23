# T1532: independent recount of T152

**Verdict: supported.** T152's values follow from its stated rule under the reader as it ran when
T152 was logged. All 23 deciding values match, and so do the other 63 cells of the report's table.
The three controls recover 0, -1 and +1 on both scores. Neither -1 nor +1 beats 0 in Currier A or
B, so F147's "refuted" follows.

| Distinct types / R | s = -1 | s = 0 | s = +1 |
|---|---:|---:|---:|
| Voynich A types, T152 and recount | 4,071 | 2,894 | 4,085 |
| Voynich B types, T152 and recount | 3,283 | 2,273 | 3,403 |
| Voynich A R, T152 | 1.10 | 0.08 | 0.84 |
| Voynich A R, recount | 1.096 | 0.084 | 0.837 |
| Voynich B R, T152 | 0.98 | 0.14 | 0.98 |
| Voynich B R, recount | 0.982 | 0.139 | 0.985 |

Recounted R is from 100 of my own shuffles. With T152's five shuffles (seeds 0 to 4) all 25 R cells
of the report round to the printed values.

## Reader

T152 was logged before task T155 changed `vx.lines` to keep the letters inside `{...}`. The logged
values reproduce only with those letters deleted, so the verdict is judged under that reader.

With the current reader (`checks_committed_loader.csv`):

| Deciding value, A or B at -1, 0, +1 | T152 | Current reader |
|---|---|---|
| A types | 4,071 / 2,894 / 4,085 | 4,144 / 2,966 / 4,165 |
| B types | 3,283 / 2,273 / 3,403 | 3,319 / 2,307 / 3,442 |
| B R at -1 and +1 (tolerance .006 and .007) | 0.98 / 0.98 | 0.989 / 0.992 |
| Smallest gain in types at -1 or +1 | +40.7% | +39.7% |

The call is unchanged: refuted.

## Independence

- Before the first-pass counts were pushed, I read the issue, results/t152.md, T152's row, F147 and
  the two-line docstring of scripts/t152_shift.py. The docstring is the title and the usage line.
- I had not read t152_shift.py. In earlier tasks I had read mx.py, vx.py and song_check.py, which
  T152 imports. I did not consult them for the first pass.
- T152's script and its imports were never run or imported. The second pass is my own code under
  their conventions.

## First pass

`blind.csv` holds the counts made before reading T152's code. The controls recovered their offsets
and the call was already refuted. Voynich counts differed from T152's, for the reasons below.

| Voynich types at -1 / 0 / +1 | A | B |
|---|---|---|
| T152 | 4,071 / 2,894 / 4,085 | 3,283 / 2,273 / 3,403 |
| First pass | 4,206 / 3,045 / 4,224 | 3,343 / 2,345 / 3,474 |

## Unstated steps

Neither the report nor the task row states these. `unstated.csv` gives the effect of each one.

| Step | T152's code | Changes a type count | Changes the call |
|---|---|---|---|
| `{...}` | letters deleted | yes | no |
| Words with `?`, `@nnn;`, `'` | dropped | yes | no |
| `<~>` | joins two words | yes | no |
| Pages and loci | no fRos | no | no |
| Edge pairs and shuffle | over a page, across lines | no, moves R | no |
| Shuffles | 5, seeds 0 to 4 | no, moves R | no |
| Control texts | 40,000 words, lines of 8, pages of 30 | yes, controls only | no |
| Bible words | letters and marks after NFC | no | no |
| Transcription file | `voynich_20261028/data/ZL3b-n.txt` | no | no |

The glyph units (ch, sh, cth, ckh, cph, cfh as one) and the removal of spaces pushed past a line
end were also unstated. The first pass chose the same.

## Text notes

1. scripts/t152_shift.py:8 calls N the "tokens scored per condition". Only the type count stops at
   10,000; R uses every token.
2. results/t152.md:1 does not say that a space pushed past a line end is removed, or give the size
   and line width of the control texts.
3. findings.csv:148 "40% more distinct words" holds as a floor under the logged reader (+40.7% to
   +49.7%). Under the current reader the smallest gain is +39.7%.
4. scripts/vx.py:29 reads `voynich_20261028/data/ZL3b-n.txt`, which is not in this checkout.

## Commands

Python 3.14 standard library, one process at nice 10, on macOS. The issue names surface-laptop-4 and
Python 3.10.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1532_recount.py ~/Source/voynich-log/dl results/t1532/blind.csv` | 0 |
| `python3.14 -I -B scripts/t1532_reviewed.py . ~/Source/voynich-log/dl results/t1532` | 0 |
| both again, writing to `<scratch>` | 0 |
| `cmp` of blind, reviewed, checks, checks_committed_loader and unstated between the runs | 0 |

`-I` ignores `PYTHONHASHSEED`, so each run drew its own random hash seed. The outputs are identical.

| Input | SHA-256 |
|---|---|
| dl/ivtff/ZL3b-n.txt | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| dl/bible/Latin.xml | `5bba9f75c06858a28ebe7b2fcc19cc32b3fbf587d6bc237ceac6fe7addd3df31` |
| dl/bible/Italian.xml | `b0b16b82485b17874e09d101f183169d53c5c7edf7e645b0a09b83f337cce752` |
