# T1571: independent recount of T117

**Verdict: refuted, on the row's stated barlines.** T117's row takes lyric barlines from the `|` of
`full_text_manuscript`. The code strips the `|` and takes barlines from Volpiano `3`/`4`/`5` for both layers.
Under the stated rule there are 11,130 lyric barline pairs, not 11,069 (D2), and lyrics keep 74% across them,
not 132% (D4). T117's own call still follows: lyrics keep at least 60%, so "no difference" (refuted) stands.

Under the code's barlines, every logged count and share reproduces.

## Deciding rows

"Stated" is the judged reading: lyric barlines from `|`, melody barlines from Volpiano (T098).
Shares are the mean over 200 draws of the code's design. Every row is in `checks.csv`.

| Id | Value | Logged | Stated | Tolerance | Stated verdict | Code's barlines |
|---|---|---:|---:|---:|---|---:|
| D1 | aligned chants | 14,407 | 14,407 | exact | pass | 14,407 |
| D2 | lyric barline pairs | 11,069 | 11,130 | exact | **fail** | 11,069 |
| D2 | melody barline pairs | 11,069 | 11,069 | exact | pass | 11,069 |
| D3 | staff-break pairs | 16,790 | 16,790 | exact | pass | 16,790 |
| D4 | lyrics kept, barlines | 132% | 74.47% | ±53.68 | **fail** | 123.40% |
| D5 | melody kept, barlines | 69% | 69.37% | ±3.88 | pass | 69.37% |
| D6 | lyrics kept, staff breaks | 83% | 73.81% | ±25.08 | pass | 74.15% |
| D7 | melody kept, staff breaks | 82% | 81.96% | ±3.62 | pass | 81.96% |
| G1 | lyrics >= 60%: no difference | refuted | 74.47% | | pass | 123.40% |

- D2 is exact and settles the verdict by itself. D4 fails by 3.85 points only.
- D4's own seed-1 draw is 78.37%, 0.05 points inside the tolerance. The plan judges the 200-draw mean.
- `SE_target` is the SD of one draw of the code's design (13.28 for D4). With the stated reading's own SD
  (7.95) the tolerance is narrower and D4 still fails.
- Counting every `|` pair, whatever Volpiano mark sits there: 12,806 pairs (D2 fails), lyrics 78.98% (D4
  passes by 0.65 points).
- Melody taken on the `|` pairs instead: 66.83% (D5 passes).

A concrete case is `dl/cantus/csv/chant.csv:901`. The text has `|` after word 10, then the incipit
`Celi enarrant`. The code puts its barline between `celi` and `enarrant`. The melody has a `7` inside a word,
which adds one part, and a closing euouae after its barline. So both sides count 12, the words are shifted
from word 8 on, and `enarrant` gets the euouae. `checks.csv` lists all 829 Volpiano barline pairs with no
`|` and all 890 `|` pairs with no Volpiano barline.

## Where the 132% comes from

Lyric excess over exact expectation, bits (`diag.txt`, not deciding):

| Pairs | Count | Excess |
|---|---:|---:|
| `\|` and Volpiano barline | 10,240 | 0.025 |
| `\|`, no Volpiano barline | 890 | 0.025 |
| Volpiano barline, no `\|` | 829 | 0.700 |
| no-break reference, seed 1 | 11,069 | 0.030 |

The commonest of the 829 are psalm incipits: `dominus regnavit` (72), `deus deus` (48), `beatus vir` (39).

593 of the 829 are in chants where a break splits a melody word (`align.txt`, post hoc). The code keeps such a
chant when the two word counts agree, as at line 901. 1,094 of the 14,407 aligned chants have a split word.
How much of the 132% comes from shifted words is not settled:

| Lyrics kept, barlines | Code's barlines | `\|` |
|---|---:|---:|
| as run | 123.40% | 74.47% |
| without the 1,094 chants | 88.64% | 79.94% |
| mid-word break ignored (30,630 chants) | 125.21% | 127.43% |

## The logged shares are single draws

The code takes one reference sample (`Random(1)`). One draw of the lyric barline share has SD 13 points around
123%. The lyric staff share averages 74%, against the logged 83%. The seed-1 replay gives 132, 69, 83 and 82.

## Unstated steps

Taken from `t117_122.py` and `mx.py`, which have one commit each (ad89c981), so the committed loader is the
logged one. The toggles change one step each. They are seed-1 values under the code's barlines.

| Step | Convention judged | Toggle | Chants | Bar / staff pairs | Lyrics bar / staff | Melody bar / staff |
|---|---|---|---:|---:|---:|---:|
| (as judged) | | | 14,407 | 11,069 / 16,790 | 132 / 83 | 69 / 82 |
| `{...}` in text | dropped | kept | 14,075 | 10,885 / 16,803 | 122 / 72 | 70 / 83 |
| chant length | 8 words or more | 1 or more | 22,038 | 12,914 / 18,029 | 121 / 87 | 64 / 80 |
| `-` in text | removed, joining | splits | 14,406 | 11,068 / 16,789 | 110 / 71 | 70 / 83 |
| break inside a melody word | splits the word | joins | 30,630 | 21,656 / 62,750 | 101 / 103 | 67 / 87 |
| two marks at one place | the strongest counts | each counts | 14,407 | 12,719 / 17,215 | 130 / 80 | 68 / 80 |

Also taken from the code, with no toggle:

- A chant needs `volpiano` and `full_text_manuscript`. Text is lowercased, `~ # |` become spaces, and words
  are runs of a-z.
- Melody drops a leading `1` and `i I w x y z W X Y Z 0 1 2 8`. Words end at 3 or more hyphens.
- Barline is `3 4 5`, staff break `7`, page break `77`, missing music `6`. Strength rises in that order.
  Page breaks and gaps count neither as a break nor as no break.
- Pair symbols are the last letter or note of one word and the first of the next, pooled over chants.
- The no-break reference is `Random(1).sample` of the same size. Excess is MI minus the mean over 5 shuffles,
  seeds 0 to 4. The 200 draws here use sample seed s and shuffle seeds 5s to 5s+4.
- The 40,000-chant limit is never reached.

## How independent

- `plan.md` and the blind counts (`blind.txt`) were pushed before the reviewed code was opened. The blind
  conventions differ (no 8-word minimum, among others) and gave 37,510 chants and lyrics 122%.
- Read before the plan: the closing comments of the T1499 and T1522 issues.
- An earlier session of this runner was shown `t117_122.py`. Earlier sessions also recounted T104
  (`t101_104.py`) and T119.
- T117's import chain loads `t045_separators`, `t054_selfcite` and `t063_two_processes`, which earlier sessions
  had read. None of their functions computes a T117 number.
- After the blind push, the reviewed loader was run beside the recount (`compare.txt`): same chants, words,
  notes and all six pair lists. A shifted pair list makes it report a difference.

## Run

Python 3.10, standard library, one process, below-normal priority. No decoding was attempted.

    bash scripts/t1571_rerun.sh OUTDIR

| Script | Output |
|---|---|
| `t1571_blind.py` | `blind.txt` |
| `t1571_recount.py` | `recount.json` |
| `t1571_checks.py` | `checks.csv` |
| `t1571_compare.py` | `compare.txt` |
| `t1571_diag.py` | `diag.txt` |
| `t1571_align.py` | `align.txt` |

After the first run, `t1571_recount.py` lost its own `checks.csv` writer, which used the wrong `SE_target` for
the stated rows. `t1571_checks.py` replaces it. No measurement code changed.

A second run under another hash seed, and the reviewed code under hash seeds 0 to 4, gave the outputs listed
above byte for byte.
