# T913 plan

Committed before the manuscript's A is read. The rule is issue #516's. These are the choices it
leaves open.

## Text

- Loci of type P in `ZL3b-n.txt` and `IT2a-n.txt`, on every page, in file order. Every P line of a
  page counts toward line positions.
- Words split at `.`, `,`, `<->` and `<~>`. `[a:b]` takes `a`. Ligature braces are removed. A rare
  glyph code is one unit. A word holding `?` is dropped.
- A paragraph-first line is one holding `<%>`.
- Timm's published text is cut into pages of 29 lines, `#` lines skipped. It has no first lines.
- Latin, Italian and Naibbe words are laid into ZL3b's line and page sizes, with its first lines.
  Latin and Italian units are letters; Naibbe's are EVA units. Types are counted over the laid text.
  A text that runs out stops at the last whole line that fits (Naibbe, 168 words short).

## Score

- A pools hits and common words over all rare tokens and offsets, above and below apart.
- p is `(1 + draws at least as large) / 100,001`; the reversed p counts draws at least as small.
- se is the sd of A over 10,000 page resamples.

## Placebo

- Donors: the rare words on the same line index of other pages with the same `$L`, `$H` and `$I`,
  never a first line. Each target token draws its own donor, 200 times.
- A target with no donor is left out, from numerator and denominator.
- Placebo A is the mean over draws. `explained-by-control` needs the supported bars and a placebo of
  at least half of A in both readings.

## Gate

- A copy permutes each page's non-first lines among their own positions.
- A plant picks a rare token and an offset at random, then replaces a common word of the line that
  far above, one that is not already a look-alike, with one of the token's look-alikes, drawn by
  frequency. Types stay rare or common as in the unplanted text.
- The plant count is set on 100 calibration copies per reading, then held for all 500 trials, so that
  the mean planted A is near .09.
- `supported`, `reversed` and `refuted` are the rule's conditions on that reading's copy, without the
  placebo.

## Beside, no verdict

k 1 to 3 and 4 to 10; A and B pages; hapax targets only.

## Order

1. Commit this plan and `scripts/t913_above.py`.
2. Run `gate`, commit and push `gate.csv`.
3. Run `run`, which refuses a verdict unless the gate's bars pass.
