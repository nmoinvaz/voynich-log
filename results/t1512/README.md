# T1512: recount of T055 (issue #1115)

## Verdict

Supported. T055's eight genre excess values and its two calls follow from its stated rule. No genre reaches +2.0%, and Voynich A and B stay above it (+2.5% and +2.7% here).

Under the reviewed code's conventions, 24 of 24 deciding rows pass (`checks.csv`, 0 failing). A second run that replays the reviewed shuffle seeds (0 to 4) prints all ten excess values to the last digit as well (`replay/checks_exact.csv`).

My blind first reading failed 3 of 24 rows. Those failures are conventions I had to guess, not disagreements with the rule (see "Blind reading").

## Deciding rows

Tolerance for an excess is 4·sqrt(SE_t² + SE_own²) + 0.05, with SE_t taken equal to SE_own (sd of one shuffle over 100 extra shuffles, divided by sqrt(5)). Word counts match exactly. Voynich real shares must print the same digit. Written into plan.md before any count.

| Text | Words (own / T055) | Excess own | Excess T055 | Tolerance | Result |
|---|---|---|---|---|---|
| Apicius | 7733 / 7733 | +0.370 | +0.2 | 0.594 | pass |
| Macer | 13967 / 13967 | -0.143 | -0.1 | 0.323 | pass |
| Dioscorides | 30000 / 30000 | +0.829 | +0.9 | 0.344 | pass |
| Liber iuratus | 30000 / 30000 | +0.787 | +0.8 | 0.403 | pass |
| Genealogies | 5209 / 5209 | -0.399 | -0.5 | 0.595 | pass |
| Census lists | 3923 / 3923 | -0.959 | -0.7 | 0.781 | pass |
| Psalms | 2230 / 2230 | -1.937 | -1.5 | 1.307 | pass |
| Latin narrative | 30000 / 30000 | -0.101 | -0.0 | 0.356 | pass |
| Voynich A | real 23.13 vs 23.1 | +2.536 | +2.4 | 0.876 | pass |
| Voynich B | real 23.60 vs 23.6 | +2.734 | +2.8 | 0.682 | pass |
| Call: no genre at +2.0 | max +0.829 | | | bar | pass |
| Call: Voynich above +2.0 | +2.536 / +2.734 | | | bar | pass |

The 24 rows are the 8 word counts, 8 genre excesses, Voynich A/B real share, shuffled share and excess (6), and the 2 calls.

The "Voynich excess" in T055's own report is a printed literal, copied from T054. It is not recomputed there. I recomputed it from T054's measure.

## Exact replay

With the reviewed shuffle (`random.Random(k).sample` per page, k = 0 to 4) the excess values are:

| Text | Replay | Printed |
|---|---|---|
| Apicius | +0.246 | +0.2 |
| Macer | -0.126 | -0.1 |
| Dioscorides | +0.876 | +0.9 |
| Liber iuratus | +0.788 | +0.8 |
| Genealogies | -0.507 | -0.5 |
| Census lists | -0.658 | -0.7 |
| Psalms | -1.516 | -1.5 |
| Latin narrative | -0.015 | -0.0 |
| Voynich A | +2.440 | +2.4 |
| Voynich B | +2.821 | +2.8 |

All ten print identically. This reading is adopted from the reviewed code, so it confirms that the code produces the table, not that the rule was found independently.

## What was run

| Step | Command | Exit |
|---|---|---|
| Judged reading | `python3 -I -B scripts/t1512_recount.py DL SRC results/t1512/final` | 0 |
| Compare | `python3 -I -B scripts/t1512_compare.py results/t1512/final` | 0 |
| Replay | same with `--set shuf=reviewed`, then `t1512_compare.py ... exact` | 0 |
| Blind | settings in `blind/settings.txt` (pushed before the reviewed code was read) | 0 |
| Variants | `variants/*` (one toggle each) | 0 |

DL is the data folder with `ivtff/` and `bible/`. SRC holds Apicius, Dioscorides and the Liber iuratus page, fetched with the URLs in `scripts/t1266_fetch.sh`. Their sha256 hashes match `results/t1266/sources.sha256`. Macer is read from the research checkout's `latin/vers.tsv`.

Runs: one process, below-normal priority, Python 3.10-compatible standard library only, about 10 s each.

Reproducibility:

- Two runs of the judged reading are byte-identical (`shares.csv` and the log, `cmp`).
- PYTHONHASHSEED 0, 1, 2, 3 and 4 give byte-identical `shares.csv`. The code uses no set or dict order in anything that is drawn.
- Re-running the blind settings with the final script reproduces `blind/shares.csv` byte for byte.

## Unstated steps

Each convention below is taken from the reviewed code. None is stated in the T055 or T054 reports. "Fitted" means I confirmed it by matching a printed number.

| # | Step | Convention taken | Effect if wrong | Fitted |
|---|---|---|---|---|
| 1 | Apicius | whole 5 pages; latin-1, tags to space, casefold, j to i, v to u, `[a-z]+` | count 7733 matches; my own reader: +0.51 | count |
| 2 | Macer | `vers.tsv` last column, same normalization | count 13967 matches | count |
| 3 | Dioscorides | split at `<text`, tags to space, NFD, drop combining marks, `[α-ως]+`; footnotes kept (45% of words) | notes dropped: -0.08; NFC Greek letters only: +0.40; both fail the +0.9 row | excess |
| 4 | Liber iuratus | latin-1; strip `[...]` and `<...>`; join `-|` and hyphen-newline; "þ e" to "the"; `[a-zþ]+`; text is mostly English | my own reading: +0.92, still passes | no |
| 5 | Truncation | first 30,000 words for Dioscorides, Liber iuratus and the narrative | counts cannot discriminate | no |
| 6 | Genealogies | 1 Chronicles 1 to 9 | count 5209 | count |
| 7 | Census lists | Numbers 1, 2, 3, 7, 26 | count 3923 | count |
| 8 | Psalms | Vulgate numbering 118, 119, 135, 136 (the English-numbered chapters give other counts); counts 2230 | 118+135: 2055; 118+136: 1897 | count |
| 9 | Narrative | first 30,000 words of the Latin Bible from Genesis | | no |
| 10 | Pages | 300-word blocks, short last block kept | | no |
| 11 | Window | the 10-token look-back stops at the page start | stream: Voynich real 23.9 / 23.9, 2 real-share rows and 1 shuffled row fail | real share |
| 12 | Voynich loader | lines `<fNNr.N,P...>`; `[a:b]` keeps a; `<->` becomes a break; `<...>` stripped; `{...}` deleted with its letters; split at `.` and `,`; keep only `[a-z]+` words (words with `?` or `@` drop); pages are folios; language from `$L=A/B` | | real share |
| 13 | Brace rule | the committed `vx` keeps letters inside `{...}`; the logged T054 values need them deleted | keep: 22.68 / 23.50, fails the printed digit | real share |
| 14 | Shuffle | within each page, `random.Random(k).sample`, k = 0 to 4 | own streams give the same call | no |
| 15 | Measure | edit distance exactly 1 on strings (substitution, insertion or deletion; identical words do not count) | | no |

Row 13 means T054's printed values reproduce only under the loader as it ran when logged. I judged under that loader, as the issue directs. The committed loader gives the following beside it:

| Voynich | Real share | Shuffled | Excess | Printed |
|---|---|---|---|---|
| A | 22.68 | 20.07 | +2.61 | 23.1 / 20.7 / +2.4 |
| B | 23.50 | 20.71 | +2.79 | 23.6 / 20.8 / +2.8 |

The excess still passes. The real-share digit does not. Failing rows under the committed loader: `results/t054.md:3`, `results/t054.md:4` (real share).

## Variants

One toggle each from the judged reading, with their failing rows (`variants/NAME/checks.csv`):

| Variant | Failing rows |
|---|---|
| committed brace rule | `results/t054.md:3`, `:4` real share |
| stream window | `results/t054.md:3` real share and shuffled share, `:4` real share |
| Dioscorides, Greek letters only (NFC) | `results/t048_055.md:5` excess +0.404 |
| Dioscorides, footnotes dropped | `results/t048_055.md:5` excess -0.082 |
| my Voynich reader | `results/t054.md:3`, `:4` real share |
| my Apicius/Macer reader | none |
| my Liber iuratus reader | none |

Dioscorides is the fragile row. Its excess ranges from -0.4 to +0.8 across tokenizations that all look reasonable, and only the reviewed one prints +0.9. In exploratory runs (not committed) all-letters tokenization with notes kept gave +3.2, and whitespace or alphanumeric tokens gave +3.9 to +4.1. No other genre is above +1.0 in any reading I ran, and the call (no genre at +2.0) holds in every variant except the exploratory whitespace and alphanumeric Dioscorides readings, which I did not judge.

## Blind reading

Before I read any T055 or T054 file, I wrote plan.md (commit e991c473) and ran my own first reading (commit ff59cdb6, `blind/`). It used a window that streams across pages, my own Voynich loader and `[^\W\d_]` Greek letters. Failing rows, from `blind/checks.csv`:

| Row | Own | Printed | Case |
|---|---|---|---|
| Dioscorides excess | +0.414 | +0.9 | `results/t048_055.md:5` |
| Voynich A real share | 23.627 | 23.1 | `results/t054.md:3` |
| Voynich B real share | 23.723 | 23.6 | `results/t054.md:4` |

Every other row passed, including both calls. After the push I read the reviewed code, adopted its conventions (rows 3, 11, 12 above) and reran.

## How independent

I did not import or run `t048_055_genres.py`, any t054 script or their imports. I wrote my own measure, loaders and shuffles.

What I knew before starting, from issue comments and logs:

- T1412: T054 shares reproduce with `{...}` letters deleted, using edit distance on characters.
- T1445: the logged Dioscorides loader keeps footnotes (45% of words).
- T1497: Liber iuratus is mostly English; the Psalms row includes Hebrew psalms 120 and 137 (Vulgate numbering); the two ratios use only the first 20,000 words.

Code I had read in earlier tasks: `t184_192.py`, `t156_161.py`, `t162_169.py`, `t051_uniformity.py`, the t044 spectrum and the T110/T116 code. T055's import chain is `compare8`, `datatypes_screen`, `numeral_tables`, `vx`, `voces`, `t054_selfcite`, `repeat_screen`, `slot_types`, `song_check`, `chord_order` and `neume_test`. None of the files above is in it, and none of those modules imports one of them. I checked the import lines of each.

Before my counts were pushed I read only the T055 and T054 reports, the task rows, F058 and the two-line docstring of `t048_055_genres.py` (it names no files or chapters). After pushing the blind counts I read `t048_055_genres.py`, `t054_selfcite.py`, `vx.py`, `datatypes_screen.py` and `voces.py`, and adopted the conventions marked in the table.

The T1412, T1445 and T1497 notes influenced my first-reading choices: brace deletion, footnotes kept, and the Vulgate psalm numbering.

## Files

```
results/t1512/
  plan.md            frozen before any check
  checks.csv         judged reading, 24 rows, 0 failing
  final/             shares.csv, settings.txt, compare.txt
  final.log
  replay/            reviewed shuffle seeds; checks_exact.csv
  blind/             first reading, 3 failing rows
  variants/          one toggle each
scripts/t1512_recount.py   counts and shuffles
scripts/t1512_compare.py   checks against the printed values
```
