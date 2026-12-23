# T1536: recount of T046 and T047

**Verdict: supported.** Under the reviewed code's conventions all 241 deciding rows of checks.csv
match, and both calls follow. No text reaches 7/8. Thai scores 3/8; Burmese, Paite, Chinantec, Ewe,
Maori and Cherokee 2/8; Vietnamese-tok and Vietnamese 5/8; Vietnamese with tones dropped 6/8 and
with all marks dropped 5/8. The Timm control scores 7/8.

The verdict depends on one unstated step. The tested Bibles were decomposed (NFD). Neither the
report nor the task rows say so.

## Blind first pass

My first pass used NFC except for Vietnamese (blind.csv, column blind of checks.csv). 11 deciding
rows differed:

| value | logged | blind |
|---|---:|---:|
| Chinantec-NT two-way pairs | 28% | 26% |
| Chinantec-NT next-symbol bits | 2.79 | 2.78 |
| Chinantec-NT symbols per unit (and its fail mark) | 5.25 fail | 4.89 pass |
| Chinantec-NT top-5 share | 36% | 32% |
| Chinantec-NT score (table and F052) | 2/8 | 3/8 |
| Ewe-NT next-symbol bits | 2.67 | 2.70 |
| Ewe-NT symbols per unit | 3.71 | 3.65 |
| Ewe-NT top-5 share | 46% | 45% |
| Burmese next-symbol bits | 3.06 | 3.07 |

The calls hold under either normalization.

## Runs

Python 3.14, standard library, one process, nice -n 10, from the repository root:

    sh scripts/t1536_run.sh ~/Source/voynich-log/dl <scratch>

It runs the recount and the check under PYTHONHASHSEED 0-4 and compares the outputs with cmp. All
exit 0 and all five are byte-identical (recount.csv, checks.csv, recount.out, check.out).

Controls (recount.out): the recount code reproduces the cached Voynich A, Voynich B, Vietnamese,
Latin and Hindi values with a difference of 0.

An earlier run of the check stopped with exit 1 on a KeyError: it read the table's separator line
as a text. The line is now skipped.

## Method

See plan.md. Voynich and reference values are the cached ones. The measures are reimplemented in
scripts/t1536_recount.py from the definitions in the shared library and the modules it imports.
Before the blind counts were committed, nothing of scripts/t046_047_mono.py was read beyond its
opening docstring line.

## Unstated steps

unstated.csv. Only the normalization changes a logged value.

## Text notes

- findings.csv:54 (F053) gives the Voynich next-word repeats as 1.24. That is language B;
  results/t046_047.md:3 gives 1.25 for language A.
- tasks.csv:47 (T046) names Chinese-tok "as available". The file is in dl/bible, but
  scripts/t046_047_mono.py:14 leaves it out and neither the report nor F052 (findings.csv:53) says
  so. F052's "no other monosyllabic or syllabic-script language" was not tested on it. Exploratory:
  it scores 3/8, so the ranking holds.
- findings.csv:53 (F052) lists Vietnamese-tok 5/8 as "same as Vietnamese". The two word streams are
  identical after tokenization, so it is not a second test.
- findings.csv:54 (F053) calls the two variants post hoc; tasks.csv:48 (T047) says they were fixed
  before running. Both can be true (chosen after Vietnamese came closest), but the note does not say
  which is meant.
