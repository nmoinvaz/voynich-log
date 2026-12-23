# T1375: recount of T201

## Verdict: supported

All 41 deciding values match to the last printed digit: the 32 cells of T201's
table, the 8 values in F203 and the call. A's gap is 1.7 points and B's is 7.0,
so exactly one language is under the 3-point bar and undecided follows.

The committed loader reproduces the logged values, so no logged-era loader was
needed. Deleting the letters inside {...} instead fails 37 deciding values.

One value fails, and it is not deciding: F203's note gives A's gap with
rare-glyph words kept as 3.3 points. The shares match (19.1 and 15.8), but the
gap from unrounded shares is 3.39, which prints as 3.4. It is still over the
bar.

| Loader | A second words | A mid-line | A gap | B second words | B mid-line | B gap |
|---|---:|---:|---:|---:|---:|---:|
| Committed (judged) | 17.1% | 15.4% | 1.7 | 17.6% | 10.6% | 7.0 |
| Rare-glyph words kept | 19.1% | 15.8% | 3.4 | 17.8% | 10.6% | 7.2 |

## What ran

Python 3.14, standard library, one process at nice 10. Data:
~/Source/voynich-log/dl/ivtff/ZL3b-n.txt (sha256 bf5b6d4a...ccafc, the same as
the copy the reviewed code reads).

| Command | Exit |
|---|---:|
| nice -n 10 python3.14 -I -B scripts/t1375_blind.py > results/t1375/blind.csv | 0 |
| nice -n 10 python3.14 -I -B scripts/t1375_recount.py (first run) | 0 |
| nice -n 10 python3.14 -I -B scripts/t1375_recount.py (second run) | 0 |
| cmp of recount.csv, checks.csv and unstated.csv between the two runs | 0 |

plan.md was committed before any count, and blind.csv before any T201 code was
opened. The blind pass matches 2 of the 32 table cells. Its gaps are 2.9 and
7.6, which give the same call.

## Unstated steps

The task row and report do not state these. unstated.csv changes one at a time
from the reviewed convention; its effect columns are exploratory.

| Step | Reviewed convention | Deciding fails if changed (of 41) |
|---|---|---:|
| Comma | separates words | 41 |
| Word filter | only a-z tokens are words; others are dropped before positions are set | 38 |
| Braces | letters inside {...} kept | 37 |
| Alternate reading | first of [a:b] | 27 |
| One-off scope | paragraph words of the same language | 24 |
| Glyph length | ch, sh and benched gallows count one | 20 |
| Second word | first line needs 3 or more words | 16 |
| fRos | left out | 15 |
| First-line position 3 on | last word left out | 9 |
| Second words of lines 2 on | line needs 3 or more words | 8 |
| <~> | deleted, so the two sides join | 2 |
| Paragraph end | <$> ignored; a paragraph opens at <%>, an @ locus or a new page | 0 |

The task row also does not say what call follows when one language passes the
bar and the other does not. F203 reads it as undecided.

## Text slips

- results/t201_205.md:11 and :15, and tasks.csv:202: "position 3 on" (row:
  "positions 3+"). scripts/t201_205.py:35 takes p[0][2:-1], which leaves out
  the last word. With it, A reads 1,144 words and 20.9% length-matched (printed
  941 and 19.7%), and B reads 3,082 and 16.5% (printed 2,698 and 14.6%).
- findings.csv:204 (F203) and findings.csv:883 (F882): A's gap with rare-glyph
  words kept reads 3.3; unrounded it is 3.4. results/t785/README.md:3 and
  results/t785/rows.md:10 repeat it. results/t785/rare/t201.md:16 holds the
  unrounded shares (.19149 and .15760).
