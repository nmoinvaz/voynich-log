# T1573: recount of T108, the chant repeat screen without recitation

**Verdict: supported.** All 45 deciding rows of checks.csv pass under the reviewed code's
conventions, and the call follows: unmerged sung words and neumes pass the screen, both merged
codings fail at lag 1 (.80 and .23 against a bar of 1.06), and their lag 2 and lags 3-10 stay
above the bar. T108 draws nothing at random: its expected rate is exact, so every ratio had to
match to the last printed digit.

| Text | Units | Lag 1 | Lag 2 | Mean 3-10 | Pass |
|---|---:|---:|---:|---:|---|
| Voynich A | 11,232 | 1.25 | 1.38 | 1.28 | yes |
| Voynich B | 23,039 | 1.24 | 1.57 | 1.29 | yes |
| Chant sung word, as is | 600,000 | 2.19 | 1.88 | 1.56 | yes |
| Chant sung word, repeats merged | 600,000 | 0.80 | 1.64 | 1.50 | no |
| Chant neume, as is | 600,000 | 2.57 | 2.15 | 1.46 | yes |
| Chant neume, repeats merged | 600,000 | 0.23 | 1.84 | 1.30 | no |

Bar: 1.06, 1.17, 1.09.

## How the count went

1. plan.md committed before any count.
2. Blind counts (blind.json) committed and pushed before any t108 file was opened. Neumes
   matched (2.57, 2.15, 1.46 and .23, 1.84, 1.30), and the call was the same. Sung words
   (2.06, 1.83, 1.60; merged .88) and the Voynich unit counts (11,300 and 23,122) did not,
   because of steps the report and task row do not state.
3. The reviewed code was then read and its conventions written into a second script of my own.
   The first run of that script failed one deciding row, word_m lag 2 (1.63 against 1.64): my
   port removed stray characters before splitting at hyphens. diag (scripts/t1573_diag.py),
   which runs only mx.py's parse function, showed 30 of 63,628 chants split differently. After
   adopting the reviewed tokenizing, 0 differ and the row passes. No tolerance was changed.

The cached chant list the reviewed loader reads (results/mx_chants.json) is in the same order
as a fresh read of chant.csv.

## Loader

The committed Voynich loader of T108 (repeat_screen.voynich_by_language) deletes letters inside
{...}, so the logged values and the committed code agree. Keeping those letters, as other
loaders do since T796, gives (recount.json, braces_kept):

| Text | Units | Lag 1 | Lag 2 | Mean 3-10 |
|---|---:|---:|---:|---:|
| Voynich A | 11,194 | 1.25 | 1.38 | 1.29 |
| Voynich B | 22,996 | 1.24 | 1.54 | 1.27 |

The bar becomes 1.05, 1.18, 1.08. No pass or fail changes.

## Steps the report and task row leave open

unstated.csv gives each with its effect. The largest:

- A sung word is its notes run together. With syllable boundaries kept, as the T003 row
  appears to do, lag 1 is 2.32 unmerged and .74 merged (the call holds).
- Barlines, line and page breaks and missing-music marks end a word.
- Only the first 600,000 units in chant order are scored.
- The Voynich loader: a-z words only, braces deleted, fRos skipped, short last page dropped.
- A stray character (bracket, ?, space) cuts a hyphen run in two. This moves merged sung-word
  lag 2 from 1.63 to 1.64.

No value depends on set order. A run under PYTHONHASHSEED=3 is byte-identical to the -I run.

## Beside, not deciding

Exploratory, looked at after the results were seen.

The T003 report's sung-word row (2.32, 1.96, 1.59) and neume mean 3-10 (1.47) differ from
T108's coding (2.19, 1.88, 1.56; 1.46). Keeping syllable boundaries gives 2.32, 1.95, 1.58.
The last two digits still differ and were not traced.

## Text slips

- results/t108.md:7 calls "Chant sung word, as is" a check but gives 2.19, while the T003 row it
  would check (scripts/datatypes_screen_result.md:18) has 2.32. T108 codes a sung word
  differently from T003 and neither file says so.
- scripts/t108_recitation.py:32 says "all chants with melody"; line 39 scores only the first
  600,000 units.

## Commands

All exit 0. One process at nice -n 10, Python 3.14, standard library only.

    python3.14 -I -B scripts/t1573_recount.py results/t1573/blind.json
    python3.14 -I -B scripts/t1573_reviewed.py results/t1573
    env PYTHONHASHSEED=3 python3.14 -B -s scripts/t1573_reviewed.py <scratch>
    python3.14 -I -B scripts/t1573_recount.py <scratch>/blind_again.json
    python3.14 -I -B scripts/t1573_diag.py

The second run of each recount script is byte-identical to the first (cmp): recount.json,
checks.csv, unstated.csv and blind.json.
