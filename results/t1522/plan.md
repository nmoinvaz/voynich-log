# T1522: recount of T056 (issue #1125)

Frozen before any count. Later choices go in README.md as fitted, not as independent evidence.

## Read before the first count

- `results/t056.md`, `results/t045.md`, the T056 and T045 rows of `tasks.csv`, F050.
- The T058, T059, T084, T085, T098 and T1522 rows, which the same row search printed.
- Docstrings of `scripts/t056_edge_lines.py` and `scripts/t045_separators.py`, printed up to the
  closing quotes. Each holds a one-line purpose and a usage line.
- Closed until the blind counts are pushed: both scripts, their imports, `results/t796/`, and the
  comments on #399 (T796), #395 (T792), #1039 (T1436), #991 (T1388).
- Exposure: earlier tasks showed me `coords.py`, `fold.py`, the T405 code and `t117_122.py`. My notes
  from them hold project conventions: the glyph units `cth ckh cph cfh ch sh`, the older rule that
  deletes `{...}`, and `mx.retention` (30-line pages, within pairs sampled to the across count,
  5 second-member shuffles). The blind counts are therefore not blind to these.

## Rule as fixed by the issue

- Text: ZL3b (`dl/ivtff`), Currier A and B. Latin, Vietnamese, Italian from `dl/bible`.
- A pair is (last glyph of word 1, first glyph of word 2). Within: neighbor words on one line.
  Across: last word of a line and first word of the next line of the same paragraph.
- Excess: plug-in mutual information in bits, minus its mean over shuffles of the second glyphs
  among the same pairs. Within pairs are sampled down to the across count.
- Kept share: across excess / within excess.
- Call: scribal-like (supported) if A and B each keep < 50% and each language keeps >= 80%.

## Blind pass (before the code is read)

- Voynich: P loci, `<%>` to `<$>` paragraphs, page `$L`, first reading of `[a:b]`, comments removed,
  words split at `.` `,` `<->` `<~>`, only a-z words kept, both brace rules reported.
- Languages: verse text, lowercased letter runs, lines of 8 words, pages of 30 lines. The page size
  is fitted to the report's counts (26,250 = 3,750 x 7; 3,625 = 125 x 29).
- Draws: 200 seeds, each one sample and 5 shuffles.

## Deciding rows and tolerances

| Rows | Count | Tolerance |
|---|---:|---|
| within, sample and across pair counts, 5 texts | 15 | exact |
| within and across excess, 5 texts | 10 | 4 x sqrt(SE_T^2 + SE_own^2) + 0.0005 |
| kept share, 5 texts | 5 | 4 x sqrt(SE_T^2 + SE_own^2) + 0.5 points |
| call: A, B < 50%; three languages >= 80% | 5 | same yes/no as logged |

- SE is the seed-to-seed standard deviation of the whole draw (sample and shuffles) at a draw count.
  SE_T uses the count the reviewed code ran, SE_own the count of my judged run; both are estimated
  from 200 seeds of my code.
- Judged run: the reviewed code's conventions and draw counts, my own stream,
  `random.Random("1522:<text>:<part>")`. A replay of the reviewed stream is reported beside it.
- A language gate (>= 80%) is judged by the 4 SE rule, not as exact.
- Loader: if the logged values need the loader as it ran on 2026-12-18 (`{...}` letters deleted),
  judge under it and report the committed loader beside it.
- Set or dict order: if any value depends on it, report hash seeds 0 to 4 and judge by the spread.

## Verdict

`supported` if every deciding row matches and the call follows. `refuted` if one fails, with a
concrete case. `undecided` if a check cannot run.

## Run

Python 3.10.0 standard library, one process, below-normal priority. Two runs byte-identical.
The solver is not used and was not built (last solver commit 73d38a1c).
