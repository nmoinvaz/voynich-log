# T1395: recount of T157

**Verdict: supported.** All 10 deciding values match under the reviewed code's convention and the
call follows: in neither A nor B does the paragraph-first share beat any of the 200 draws, so the
title words are not fused.

It rests on one choice, fixed in plan.md before the counts: where the text and the code differ, the
code is followed. T157's task row says "mid-line words". The code draws from every word but the
paragraph-first one. Read literally, the row gives matched means that fall outside tolerance
(see Failing rows). The call is the same either way.

| Currier | Title words | Splittable | Matched mean, T157 | Matched mean, recount | Draws beaten |
|---|---:|---:|---:|---:|---:|
| A | 203 | 50.7% | 63.0% | 63.0% | 0.0% |
| B | 443 | 51.2% | 77.2% | 77.2% | 0.0% |

The recount matches the report's full floats for both shares and both matched means. The committed
loader does this, so the brace-deleting loader is not needed. With letters inside `{...}` deleted
the values are 201 and 441 words, 51.7% against 65.3% and 51.9% against 81.8% (counts.csv).

F159's later values (46.7% against 61.8%, 50.6% against 77.1%) reproduce when words with `@ddd;`
are kept. The Latin control was out of scope and is taken as printed.

## What ran

Both from the repository root, on macOS with python3.14, standard library, one process at nice 10.
Data: `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt`.

| Command | Exit | Output |
|---|---:|---|
| `nice -n 10 python3.14 -I -B scripts/t1395_blind.py > results/t1395/blind.txt` | 0 | blind.txt, pushed before T157's code was opened |
| `nice -n 10 python3.14 -I -B scripts/t1395_recount.py > results/t1395/run1.txt` | 0 | checks.csv, unstated.csv, counts.csv |
| the same into run2.txt | 0 | byte-identical to the first run |

Checks: 26 of 28 pass, 10 of 10 deciding.

## Blind pass

It gave 234 and 479 title words, 44.0% against 56.0% in A and 47.2% against 72.1% in B, with no draw
beaten. The call already agreed; the counts did not, mostly because it kept words under 4 glyphs.

## Failing rows

Added after the results were seen, so they do not decide.

| Row | T157 | Mid-line words only | Difference | Tolerance | Where |
|---|---:|---:|---:|---:|---|
| Matched mean A | 63.0% | 64.6% | +1.6 points | 1.3 points | tasks.csv:158, results/t156_161.md:23 |
| Matched mean B | 77.2% | 78.2% | +0.9 points | 0.8 points | tasks.csv:158, results/t156_161.md:24 |

## After the results

The first run of the recount script assumed that T157 was logged with brace letters deleted, and
failed the counts. The committed loader then matched to the full float, so the script was switched to
it. No tolerance changed. plan.md says F159's later values are compared under the committed loader;
they belong to the loader that keeps `@ddd;` words and are compared under that one. Neither choice
decides.

## Unstated steps

The effect of each, changed one at a time, is in unstated.csv.

| Step | Reviewed convention | Effect of the other reading |
|---|---|---|
| Braces | letters kept | A 201 words, B 441; shares and matched means rise |
| Rare glyphs | words with `@ddd;` dropped | A 210, B 445; the F159 later values |
| Pages | fRos pages left out | B 446 words, 51.3% |
| Paragraph start | `<%>` or an `@` locator | `<%>` only: B 440 words, 50.9% against 76.9% |
| New page | starts a paragraph | none |
| Words under 4 glyphs | left out of the title words | A 234 words, 44.0% against 54.6%; B 478, 47.5% against 71.5% |
| Matched pool | all words but the paragraph-first one | mid-line only: 64.6% and 78.2% |
| Vocabulary | all paragraph words, title words included | without them: 49.8% in A, 47.9% in B |
| Draws | with replacement, seed 5 | seed 1: A matched mean 63.1% |

The blind pass already agreed on the glyph units (`cth ckh cph cfh ch sh` as one), the first of
`[x:y]`, and `<->` and commas as word breaks.

## Text slips

1. tasks.csv:158 says the comparison words are "mid-line words". scripts/t156_161.py:71 takes every
   word but the paragraph-first one, line ends and first words of later lines included.
2. results/t156_161.md:20-24 heads a column "Title words" without saying that paragraph-first words
   under 4 glyphs are left out (scripts/t156_161.py:76). That is 31 words in A and 35 in B.
