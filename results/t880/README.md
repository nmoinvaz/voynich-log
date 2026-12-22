# T880 · Earlier readings more often match the spelling common on other pages

**Supported.** Where the two modern readings disagree, both earlier transcriptions match the spelling
more frequent on other pages more often than expected from their page-level preferences. The effect
also appears among alternatives of equal glyph length.

| Reading | Comparison | Matches / sites | Share | Expected share | Exact upper p |
|---|---|---:|---:|---:|---:|
| FG2a | All | 402 / 661 | 60.82% | 54.94% | .00004217 |
| CD2a | All | 195 / 298 | 65.44% | 56.52% | .00002704 |
| FG2a | Equal length | 232 / 373 | 62.20% | 57.34% | .01023 |
| CD2a | Equal length | 120 / 194 | 61.86% | 53.15% | .001354 |

Only the two all-site rows decide under the [plan](plan.md). Equal length uses T409 glyphs.
The older files describe the same ink. Their conversion tables also use both modern references.
The common spelling could be correct. These comparisons cannot establish accuracy, copying or editorial intent.

## What the test holds fixed

Count each readable word agreed on by ZL3b and IT2a once. Remove the whole focal page before ranking
the alternatives at a disputed slot. Within each page exchange which sites match ZL in the earlier
transcription, holding the number of matches fixed. X counts sites where ZL is both more frequent elsewhere and
matched by the older file. Each unit increase in X adds two common-spelling matches at fixed margins.
The exact inclusive tail uses a convolution of page hypergeometric distributions. Reversing the two
modern references preserves the results.

| Reading | All pages | Variable overlap | Fixed overlap | X | Expected X |
|---|---:|---:|---:|---:|---:|
| FG2a | 165 | 74 | 91 | 165 | 145.57 |
| CD2a | 93 | 32 | 61 | 132 | 118.71 |

The issue's page counts describe variable overlap. Fixed pages remain in the denominators and contribute
the same number of matches under every shuffle. See [margins](margins.csv) and [scores](score.csv).

## Coverage and checks

T442b's pooled rows reproduce before the new filters.

| File | Disputes | ZL | IT | Neither |
|---|---:|---:|---:|---:|
| FG2a | 1,154 | 312 | 589 | 253 |
| CD2a | 524 | 263 | 134 | 127 |

Numeric P lines split at commas and both drawing marks. Unreadable tokens keep their place.
The reference sample includes lines missing from the earlier files.

| Reference unit | Counts |
|---|---:|
| Unpaired lines | 1 |
| Unequal token counts | 1,166 |
| Aligned lines | 2,952 |
| Unreadable slots | 217 |
| Identical readable slots | 22,041 |
| Disputed readable slots | 1,614 |
| Off-page ties removed | 401 |
| Ranked disputes | 1,213 |

| File | Missing line | Unequal count | Neither spelling | Kept | Further loss for equal length |
|---|---:|---:|---:|---:|---:|
| FG2a | 64 | 379 | 109 | 661 | 288 |
| CD2a | 691 | 183 | 41 | 298 | 104 |

Before scoring, both frozen margin hashes and the toy tests passed. Omitting page removal failed the
rank reversal check as intended. Both files passed the [controls](gate.csv). Each arm used 200 draws.

| File | X cutoff | Null calls | Exact false-call rate | Fourfold plant calls | Exact power |
|---|---:|---:|---:|---:|---:|
| FG2a | 155 | 6 | .032374 | 200 | .999999 |
| CD2a | 125 | 11 | .035876 | 199 | .994610 |

## Replay

From the worktree root, set REPO to the local voynich-research checkout and DATA to the local dl directory.
Use the project Python environment. Omit --verify to regenerate the CSV files. The mutation is expected to fail.

```sh
nice -n 10 python3 -I -B scripts/t880_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t880_score.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t880_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=page
```
