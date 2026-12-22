# T896 plan

Committed before any word after a mid-line m is read. The rule is issue #499's. These are the
choices it leaves open.

## Text

- Loci of type P in `ZL3b-n.txt` and `IT2a-n.txt`. A line holding `<%>` is a paragraph first line and
  is left out. Lines of one word are left out.
- Words split at `.`, `,`, `<->` and `<~>`. `[a:b]` takes `a`. Ligature braces are removed. A rare
  glyph code is one unit. An unreadable `?` is a glyph like any other.
- A mid-line m word is a word whose last unit is `m` with another word after it on its line,
  including a line's first word. Closers r, l and n likewise.
- A pair is two neighboring words of a line. A pair straddling `<->` or `<~>` is in no arm.

## Score

- Per Currier language (`$L`; pages without one form their own group), over the lines above:
  start = first word's first unit; mid = the first unit of every word that is neither first nor last.
- Words following a mid-line m are left out of the mid counts, so the weights never read them. The
  pilot pooled them into mid.
- Weight of glyph g: `log((start_g+.5)/(starts+.5G)) - log((mid_g+.5)/(mids+.5G))`, G the glyphs
  seen in either. An unseen glyph weighs 0.
- Score = weight / (mean weight of starts - mean weight of mids).

## Statistic

- Strata: (page, next word is the last on its line). `d_x` uses strata holding both m and x pairs:
  `sum(S_m - k * mean_all) / sum(k (N-k) / N)`, with k m pairs among N.
- SE = `sqrt(sum k (N-k)/(N-1) var) / sum(k (N-k)/N)`, var over the stratum's N pairs.
- p: labels exchanged within each stratum. `p_high = (1 + draws >= observed) / (1 + draws)`,
  `p_low` likewise. 100,000 draws; 10,000 inside a gate trial.
- "All >= .25 with p <= .005" uses `p_high`; "all <= -.25" uses `p_low`.
- Refuted takes the x with the smallest `d_x` and asks that `d_x + 1.96 SE_x < .25`.

## Gate

- Stand-ins for the m pairs are drawn from one closer's pairs in the same stratum, as many as the m
  pairs there but at most half of the closer's pairs; strata where the closer has one pair or none are
  skipped. They leave the closer's pool, and the full rule compares them with r, l and n.
- r-like q .67: each stand-in's next word is replaced, with probability .67, by a line-start word of
  the page's language. Supported in >= 900 of 1,000.
- l-like and n-like q 0: supported in <= 10 of 1,000 each.
- Beside, no bar: the same stand-ins' refuted counts, r-like q 0 and r-like q .50.
- The m pair counts per stratum are margins: they use word endings and positions only.

## Beside, no verdict

- A and B apart: `d_x` and its p within each language.
- Per closer and gap (certain space, comma, drawing): pairs, mean score, and the shares of y, d, s
  and t as the next word's first unit; line starts and mid for comparison.
- Across a comma: `d_x` with both arms restricted to comma pairs.
- After a drawing gap: `d_x` with every straddling pair in place of the m arm.

## Order

1. Commit this plan and `scripts/t896_restart.py`.
2. Run `gate`, commit and push `gate.csv`.
3. Run `run`, which refuses unless the six gate checks pass.
