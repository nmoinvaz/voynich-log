# T1422: recount of T064

## Verdict
**supported.** 19 of 19 deciding values match under the loader as it ran when T064 was logged
(paragraph lines, letters inside {...} deleted, Voynich counted in glyph units). The call follows:
refuted, word-length shape does not separate the Voynich from the languages.

| A / B, glyph units | Printed | Logged loader | Committed loader | Blind pass |
|---|---|---|---|---|
| Tokens | not printed | 11,232 / 23,039 | 11,194 / 22,996 | 11,462 / 23,901 |
| Mean | 4.11 / 4.60 | 4.11 / 4.60 | 4.15 / 4.62 | 4.17 / 4.61 |
| CV | .39 / .36 | .39 / .36 | .39 / .35 | .39 / .36 |
| Skew | +.26 / +.11 | +.26 / +.11 | +.27 / +.11 | +.28 / +.10 |

Six deciding rows do not match under the committed loader, which keeps brace letters:
A mean, A skew, B mean, B CV, and F059's CV low end and skew A. The calls are unchanged.

## Letters
The issue says "word length in glyphs and in letters" has these values. The report prints one
Voynich value, which is in glyph units. Letters do not give it (logged loader):

| A / B, letters | Value |
|---|---|
| Mean | 4.75 / 5.07 |
| CV | .38 / .35 |
| Skew | +.11 / -.01 |

Read as a claim about letters too, the printed values would fail. The plan set glyph units as
deciding before any count. The call would be the same in letters.

## Scope
The eight languages and Timm were taken as printed and not recounted. F059's quotes of them agree
with the report's table.

## What ran
From the repository root, Python 3.14, one process at nice 10, all exit 0:

    python3.14 -I -B scripts/t1422_recount.py ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt   # blind, twice, identical
    python3.14 -I -B scripts/t1422_checks.py ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt results/t1422
    python3.14 -I -B scripts/t1422_checks.py ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt <scratch>   # cmp identical

The blind counts (blind.csv) were committed and pushed before T064's code was opened.
The shared glyph and moment code was moved to scripts/t1422_common.py afterwards; the blind
output is unchanged. T064's script was read, not run.

Files: plan.md, blind.csv, checks.csv, readers.csv (one reading changed at a time, run after the
code was read), unstated.csv.

## Unstated steps
See unstated.csv. Those that move a printed digit: glyph units against letters, brace letters,
paragraph lines only, and splitting on the uncertain space.

## Text slips
- results/t064.md:1-13: no unit is given. Lines 3-5 (Voynich, Timm) are in glyph units and
  lines 6-13 (languages) in letters.
- scripts/t064_wordlen.py:1: the usage names BIBLES and WORK, which the script ignores; Bibles
  are read from DL/bible.
- findings.csv:60 (F059): "just below Hebrew (+0.33)" covers B's +0.11, which is .22 below.
  Loose wording; the numbers are right.
