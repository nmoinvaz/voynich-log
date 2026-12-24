# T1738: recount of T434l (F504), plan

Fixed before any count. Read so far: issue #1344, results/t434/summary.md, t434l.md,
t434l_controls.md, finding F504, and file listings and headers of the data.

## What is counted

For ZL3b-n (primary) and IT2a-n (replication), ~/Source/voynich-log/dl/ivtff:
paragraphs; W (share whose last line holds one word) with its page-bootstrap 95% CI;
W for A and B pages; seven pours; widow-control gate; W0, Wc, bar; the call. Beside
these: squeeze ratios, last lines of 1/2/3 words, the any-locus count of one-word
paragraph ends, Timm's own paragraph-final lines, and the addendum ratios.

## Parse steps

1. Loci are `<page.n,xTy>` rows; page variables come from the page header (`$L` for A/B).
2. Text: drop `<!...>`, `<%>`, `<$>`; `<->` and `<~>` separate words; `[a:b]` takes `a`;
   braces are removed and their letters kept (if the logged values need the older loader
   that deleted them, judge under it and report both); `@nnn;` is one character;
   split on `.` and `,`; drop empty tokens; keep tokens with `?`.
3. Lines: P0 loci only. A paragraph runs from `<%>` to `<$>`; the marks count even on a
   dropped locus. Paragraphs need 2 or more lines.
4. Line width: characters of its words joined by single spaces.

## Pours

- Each paragraph gets exactly its own word count. Line k gets the width of the
  paragraph's line k; the last line and any further line get the median width of the
  paragraph's non-final lines. A line always takes at least one word.
- Own words: all words of the analyzed paragraphs, shuffled once. Naibbe:
  results/naibbe/sr_0.02.txt in file order. Timm:
  dl/timm_gen/repo/executable/generate/generated_text.txt in file order.
- Greedy: words are added while they fit.
- Fit: once the room left is under twice the stream's mean word length, the longest of
  the next 20 words that fits is taken from the stream and ends the line.
- Widow pulled up: own-word greedy pour; a lone last word is moved to the line above.
- CI: 1,000 resamples of pages with replacement, 2.5 and 97.5 percentiles.
- One draw per pour, seed 1738. Python random, standard library only.

## Controls, call, abstain

- Gate: widow-pour CI upper bound below the lowest CI lower bound of the six other pours.
- W0 = mean W of the six pours, Wc = W of the widow pour, bar = (W0 + Wc) / 2.
- Call of the target, as read from the report: with the gate passed in both editions,
  "widows avoided" if the Voynich CI upper bound is below the bar in both.
- The gate and the pours are computed and written out before the manuscript is scored.
- Abstain (undecided) if a check cannot run; a failed gate leaves the manuscript call
  unscored.

## Tolerances

- Exact: paragraph counts, A/B counts, lone-word counts and shares of the manuscript,
  1/2/3-word last lines, any-locus counts, Timm's own count, manuscript squeeze ratios
  and addendum ratios, to the last printed digit.
- Pour shares, W0, Wc, bar (draw-based): within 4 * sqrt(SE_target^2 + SE_own^2) + half
  the last printed digit, SE = sqrt(p(1-p)/n), n = paragraphs; where p is 0 or 1 in
  either run, SE from pbar = (hits_target + hits_own + 1)/(n_target + n_own + 2).
  W0 is the mean of six pours: its SE is sqrt(sum SE_i^2)/6. SE(bar) =
  sqrt(SE_W0^2 + SE_Wc^2)/2. Pour squeeze ratios use the sample SE of the ratios.
- CI endpoints: SE_end = 0.0845 * SE_boot for 1,000 resamples (quantile noise), with
  SE_boot from the own bootstrap. Manuscript endpoints: 4 * sqrt(2) * SE_end + 0.0005.
  Pour endpoints add the pour draw: 4 * sqrt(2 * (SE^2 + SE_end^2)) + 0.0005.
  Endpoints at 0 in both runs must be equal.

## Which rows decide

Deciding, in both editions: paragraph count, manuscript lone count and W with CI, A and
B counts and W with CI, the seven pour W values with CIs, gate outcome, W0, Wc, bar, and
the call. Compared but not deciding: squeeze, 1/2/3-word distribution, any-locus count,
Timm's own lines, the exploratory addendum and the finding's carry-down wording.

## Decision rule (issue)

supported if every deciding value matches and the gate outcomes and the call follow;
refuted if one fails, with a concrete case; undecided if a check cannot run.
