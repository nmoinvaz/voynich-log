# T1387: recount of T138's paragraph-closing endings

## Verdict

**Supported.** All 73 deciding values match under T138's conventions with the
loader as it ran when T138 was logged (letters inside `{...}` deleted). The calls
follow: B's closing forms are -in and -ey, and A has none.

Under the committed loader (`zl_lines` in scripts/t130_133.py, which keeps brace
letters) 62 of 73 match and the calls are unchanged.

| value | T138 | logged loader | committed loader |
|---|---:|---:|---:|
| A -dy other | 154 | 154 | 155 |
| A -dy other share | 11.6% | 11.6% | 11.7% |
| A -dy ratio | 1.03 | 1.03 | 1.02 |
| A -dy p, adjusted | 0.48, 0.96 | 0.48, 0.96 | 0.49, 0.98 |
| B -dy p | 0.0024 | 0.0024 | 0.0025 |
| B -in p, adjusted | 1.4e-07, 8.6e-07 | 1.4e-07, 8.6e-07 | 1.5e-07, 8.8e-07 |
| B -ey p, adjusted | 1.2e-07, 7.4e-07 | 1.2e-07, 7.4e-07 | 1.3e-07, 7.5e-07 |
| B -or adjusted p | 0.038 | 0.038 | 0.039 |

Failing cases under the committed loader are at results/t138_141.md lines 6, 7,
8, 9 and 12; checks.csv names each one.

## Blind first pass

blind.json was committed and pushed before any T138 script was opened. It matches
20 of 73 deciding values (scored afterwards) and gives the same calls. The misses
come from the unstated steps below. It also tested a seventh B ending, -hy,
because it counted characters rather than glyphs.

## Unstated steps

The T138 section, task row and F136 do not state these. Each was switched alone,
from T138's convention to the alternative. The counts are of failing deciding
values out of 73. No switch changes either call. unstated.csv has the details.

| step | T138's convention | alternative | fails |
|---|---|---|---:|
| brace letters | deleted (loader as logged) | kept | 11 |
| glyph | ch, sh, cth, ckh, cph, cfh are one glyph | one character | 6 |
| one-glyph words | stay in the totals | dropped | 43 |
| unreadable words | dropped before taking the line's last word | line lost | 38 |
| apostrophes | word is unreadable | apostrophe removed | 8 |
| `<~>` | joins words | splits | 0 |
| pages | fNr and fNv only (no fRos) | fRos included | 29 |
| comma | splits words | joins | 30 |
| `[a:b]` | first reading | last reading | 40 |

Both passes read paragraph loci only and took `<$>` as the paragraph end (F136's
notes state the latter).

## Run

From the repository root:

    nice -n 10 python3.14 -I -B scripts/t1387_blind.py ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt
    nice -n 10 python3.14 -I -B scripts/t1387_recount.py ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt . results/t1387

Each ran twice and exited 0 both times. The two outputs of each were
byte-identical (cmp). The recount writes counts.json, checks.csv and
unstated.csv; run1.log and run2.log are its printed summaries. No value is
draw-based, so no draw tolerance applies.

## Text

No numeric slip found in results/t138_141.md lines 1-12, T138's task row or F136.

## Exploratory, after the results

- findings.csv line 137 says B's paragraph-final words avoid -am. T138's test is
  one-sided upward (p = 1) and does not test avoidance. A lower-tail Fisher test
  gives p 5.9e-09, 3.5e-08 times six endings (explore.log).
- T796 had already stored T138's script output under both loaders in
  results/t796/raw/. All 56 table cells there equal this recount's, discard
  against the logged loader and current against the committed one. F136 carries
  no note that the committed loader moves its printed values.
