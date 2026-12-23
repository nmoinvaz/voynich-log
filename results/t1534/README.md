# T1534: recount of T042

**Verdict: supported.** All 73 deciding values match to the printed digit, and the call follows: no
syllabified text reaches 7/8. Latin scores 1/8, Italian 3/8, German 2/8.

The match depends on T042's unstated rule for consonant clusters. It was taken from the reviewed code, as
the issue directs.

| Row | pair order | place info | two-way | next bits | signs | top-5 | repeats | one-off | agrees |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Latin | 71% | 10% | 51% | 2.69 | 2.57 | 50% | 0.18 | 0.90 | 1/8 |
| Italian | 82% | 13% | 39% | 2.58 | 2.32 | 50% | 0.15 | 0.92 | 3/8 |
| German | 74% | 9% | 36% | 2.58 | 2.99 | 48% | 0.26 | 0.63 | 2/8 |

Voynich A and B, Vietnamese (5/8) and Timm (7/8) are the cached values and match too. No measure needed a
draw tolerance. The Bibles do not go through the Voynich loader, so the later brace-reading change does not
touch the syllable rows.

## Blind pass

Counted and pushed before T042's code was opened (`blind.md`), with our own syllable rule. Latin scored
1/8, Italian 3/8 and German 1/8. No syllabified text came near 7/8.

German differs on one measure. Next-symbol bits has an upper bound of 2.5866; T042's rule gives 2.5845 and
ours gave 2.5906. So German's second agreement rests on a 0.002-bit margin and on the cluster rule. The
call does not.

## Unstated steps

Each row swaps one of T042's choices for the blind one (`unstated.csv`).

| Step | T042 | Blind | Effect |
|---|---|---|---|
| Vowels | a set per language | NFD base `aeiouy`, `æ`, `œ` | none |
| Clusters that start a syllable | `b c d f g k p t` + `l`/`r`; `qu ch th ph gn sc sch st sp pf tz gl` | `b c d f g p t` + `l`/`r`; `ch ph th sch gn` as one consonant | 9 cells; German score 2/8 to 1/8 |
| Amount of text | first 40,000 words | all loaded words (about 60,000) | none |

The report states none of the three. Unit boundaries (one syllable per unit, no line breaks) and words with
no vowel (one syllable) were the same in both.

## Text slip

`findings.csv:43` (F042): syllables "never repeat from one unit to the next (0.15 to 0.26 against 1.25)".
The ratios are right, but "never" is not. In the first 20,000 syllables, the number of adjacent identical
pairs is 34 in Latin, 38 in Italian and 62 in German (`judge.log`). "Rarely repeat" fits. The verdict is not
affected: the plan did not list wording as deciding.

## Commands

Run from the repository root on a Mac mini with python3.14. The issue names another runner; the
coordinator's brief set this one.

| Command | Exit |
|---|---:|
| `nice -n 10 python3.14 -I -B scripts/t1534_recount.py ~/Source/voynich-log/dl results/t1534` | 0 |
| `nice -n 10 python3.14 -I -B scripts/t1534_judge.py ~/Source/voynich-log/dl results/t1534` | 0 |
| both again into `<scratch>`, then `cmp` on each output | 0 |

Before the first count, importing the library stopped twice (exit 1), because its modules read four
arguments from the command line at import. The script now passes them.

## Independence

- `scripts/t042_syllables.py` was first opened after the blind counts were pushed. T042's logs were not read.
- `compare8.py` and `slot_types.py` were read. The modules they import were run, not read; the two
  import errors showed one line each of `repeat_screen.py` and `datatypes_screen.py`.
- T042 imports only `compare8` and `slot_types`.
- An earlier task's notes say this runner read `scripts/t101_104.py`, which T103's row says uses T042's
  syllabifier. Nothing of it was recalled for this recount.
- The recount does not import T042's script.
