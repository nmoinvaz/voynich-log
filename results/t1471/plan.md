# T1471 plan: independent recount of T419c

Written before any count. Inputs read: issue #1074, `results/t419c/t419c.md`, T419's row in
`tasks.csv`, F459 in `findings.csv`, and the headers and markup of `dl/ivtff/ZL3b-n.txt` and
`IT2a-n.txt`. No T419 script or log has been opened.

## Data and parse

1. Files: `ZL3b-n.txt` (ZL) and `IT2a-n.txt` (IT) in `~/Source/voynich-log/dl/ivtff`.
2. A page is one `<fNr>` / `<fNvK>` header. Its variables `$Q` quire, `$B` sheet number within the
   quire, `$L` Currier language (the report's "layout", A or B), `$H` hand, `$I` illustration.
3. Every locus of every type is read.
4. Markup: drop `<!...>`, `<%>`, `<$>` and every other `<...>` tag; `<->` and `<~>` split words.
   `[a:b]` takes the first reading. Braces are removed and their letters kept. Apostrophes are
   deleted. `.` and `,` both split words. A word holding `?` or `@` is dropped. Letters are
   lowercased.
5. A run is a maximal run of `e` (e strokes) or of `i` (i minims) inside a word, length 1 or more.
   Each run is one token.
6. A frame is the word with that one run replaced by `*`, kept separately for e and i. The frame
   mean is over all runs of that frame in the same transcription and layout, on every page.
7. A page residual is the mean of (run length - frame mean) over its runs. A page qualifies for a
   glyph with 10 or more runs of it.

## Sheets, S1, S2

- A sheet is (`$Q`, `$B`). Partners are two pages of one sheet on different leaves (different folio
  number), same layout. A sheet counts for a layout when it has at least one such pair among pages
  with any text.
- S1: mean of (r1 - r2)^2 over partner pairs with both pages qualifying.
- S2: Pearson r of e and i residuals over pages qualifying for both.
- Null: 5,000 permutations of residuals (S2: of the i residual) among qualifying pages of the same
  (`$Q`, layout, `$H`, `$I`). S1 z = (null mean - observed) / null sd. S2 z = (observed - null
  mean) / null sd. The sd is the population sd.
- Descriptive: mean residual of qualifying pages by `$H`, per layout and glyph.
- Call per layout and test, when both controls pass in both transcriptions: each transcription is
  tied at z >= 3, not tied at z < 2, else undecided; the two must agree. Otherwise control-failed
  (a test fails if either transcription's control fails).

## Controls

- 100 draws per arm, each scored with 5,000 permutations.
- Negative: run lengths shuffled among the runs of one frame (within layout). Pass share: z < 2.
- Positive: the same shuffle, then each unit (sheet for S1, page for S2) draws a sign of +1 or -1
  and each of its runs moves by that sign with probability 0.15. In S2 the page's e and i runs
  share the sign. No floor. Frame means are recomputed. Detection share: z >= 3.
- A control passes when both shares are 0.80 or more.
- Seeds: `random.Random` seeded with a string naming the transcription, layout, test, arm and draw.

## Checks and tolerances

Every row of `checks.csv` decides the verdict:

| Rows | Tolerance |
|---|---|
| Sheet, pair and page counts | exact |
| S1 statistic, r, hand means | equal at the report's printed digits |
| Voynich z (ZL, IT, and F459's copies) | 4 SE of the difference + 0.005 |
| Control detection shares, F459's plant range ends | 4 SE of the difference + 0.005 |
| Control mean z | 4 SE of the difference + 0.05 |
| Control pass or FAIL, per-test calls, final call | exact |

- z from n permutations: SE = sqrt((1 + z^2 / 2) / n), with n = 5,000 on both sides until the code
  is read.
- Share from n draws: SE = sqrt(p (1 - p) / n). At 0 or 1 in either run, both SEs come from
  pbar = (hits_target + hits_own + 1) / (n_target + n_own + 2).
- Mean z from n draws: SE = sd of own z over draws / sqrt(n).
- The target's draw count is taken as 20 (its shares are multiples of 0.05) until the code is read.
- A control pass that differs while both shares are within tolerance is reported as a fail of the
  exact row and judged by the issue's rule for gates decided by draws.

## Verdict

supported if every row passes; refuted if one fails under the reviewed code's convention, with a
concrete case; undecided if a check cannot run. Steps this plan fixes that the report does not
state are compared with the code only after the counts are pushed, and listed in `unstated.csv`.
