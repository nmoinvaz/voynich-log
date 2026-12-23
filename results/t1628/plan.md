# T1628 plan: step or slope in the A-form share along the line

Written before any position-based value was computed. Only the twin lists (`twins_IT2a.csv`,
`twins_ZL3b.csv`) exist, built from mid-line type counts. This sprite has no git credentials, so
nothing is committed or pushed here; the coordinator commits. plan.md and the twin files are
hashed into every control file, and `score` refuses to run if plan.md changed after the controls.

## Hypothesis and alternative

A 15th-century scribe's hand warms up after starting a line (heavier forms sh, qo, k in the first
mid-line words). Then the share of the lighter forms ch, o, t rises in the first mid-line slots and
stays flat: concave, negative curvature. The alternative is a steady cause across the line (pen
load, room left): the share rises evenly, curvature 0. IT2a decides; ZL3b is exploratory.

Favors the step over the slope: null-centered quadratic term b2 with a 95% interval below 0.
Favors the slope: interval including 0 with a positive linear term. Refutes the step: b2 interval
including 0 and linear term positive with an interval above 0.

## Units and parsing

* Lines: IVTFF loci whose type code is `@P?` or `+P?` (paragraph text; `*P`, `=P` and all other
  text types dropped, as in T1600). Lines with at least 7 words, counting every word.
* Words: `<!...>` comments removed; `<->` and `<~>` drawing gaps read as spaces; commas read as
  spaces; other `<...>` markers (`<%>`, `<$>`) removed; ZL `[a:b]` takes the first reading `a`;
  `{...}` braces and `'` dropped (ligature marks); `.` splits words.
* A word is a usable token only if it matches `[a-z]+` after this. Words with `?`, `!`, `@123;`
  codes stay in the line (so word indexes are physical) but are never tokens.
* Glyph units: cth, ckh, cph, cfh, ch, sh are single units; every other letter is its own unit.
  So `t` and `k` are only the standalone letters (not inside cth, ckh).
* Rightwardness r = word index (0 = first) over (words - 1). Mid-line = neither first nor last,
  so slots 1 .. n-2; "first two mid-line slots" = indexes 1 and 2.

## Twin classes (listed from type counts alone, committed before any position)

* chsh: initial unit ch against sh, rest of the word identical. A form = ch.
* oqo: initial o against initial qo (q then o), rest identical. A form = o.
* tk: exactly one standalone t or k unit in the word; two words are twins if they match in all
  other units. A form = t. Words with two or more t/k units are not tokens of tk (plan choice so
  each token sits in one class; T1607 may have let them pair).
* A class is kept if each twin has at least 30 mid-line tokens in that corpus (mid-line tokens in
  lines of 7 or more words). Counts per corpus: IT2a 16 / 21 / 19 classes (chsh/oqo/tk); ZL3b
  16 / 22 / 19. Each corpus uses its own list. A pair needs at least 5 classes (all have).

## Statistic

For each token of a kept class, y = 1[A form] - p, where p = n_A / (n_A + n_B) is that class's
mean A share over its mid-line tokens. y has mean 0 within every class, so twin identity, line
length and the A share do not enter the pooled value.

Per pair, least squares over all its tokens: y = b0 + b1 r + b2 r^2.

**Plan choice where the rule is open:** the rule writes `outcome = b1 r + b2 r^2`. The primary
fit adds the intercept b0. Reason: y is centered and r is not (mean near .5), so a no-intercept
quadratic is forced through 0 at r = 0 and returns b2 > 0 for a perfectly linear rise (worked
example, r uniform on .1 to .9: a centered linear rise of slope s gives literal b2 = +1.9 s), which would make the planted-slope bar
(interval including 0) unreachable. The literal no-intercept fit is computed too and reported as
secondary, with its own control counts; it does not decide.

Null-centered b2 = b2 - mean b2 of 1,000 within-line shuffles (mid-line words shuffled within each
line, first and last fixed; the pair's tokens receive random distinct mid-line slots), seed 1628.
Interval: 1,000 bootstraps of lines (all eligible lines, including those with no token of the
pair), seed 1628, 95% percentile interval of b2 shifted by the same null mean. Linear term b1: raw,
same bootstrap, 95% percentile interval.

## Controls (scored first, on IT2a and, for the exploratory arm, ZL3b)

Each draw starts from a within-line shuffled copy of the corpus (tokens of the pair get random
mid-line slots in their own line; classes and lines kept). Plant sizes use the ZL3b D that T1607
logged: +.0542 chsh, +.0335 oqo, +.0389 tk (D = token-weighted mean over classes of mean r of A
minus mean r of B, class weight n_A + n_B). Each pair is planted separately.

* Step: each A token chooses its slot among the line's pair slots with weight c on mid-line
  slots 1 and 2 and weight 1 elsewhere (B tokens take the rest at random). So A forms are moved
  right only out of the first two slots. c in [0, 1] is set by bisection so D equals the target
  (mean of 3 fixed-seed copies).
* Slope: weight 1 + g (r - .5), floored at .02, g in [0, 1.96], set by bisection to the same D.
* If c = 0 (or g = 1.96) cannot reach the target D, the pair is undecided for lack of power.
* 20 draws each, seeds derived from "1628|ctl|corpus|pair|kind|draw". Inside a control draw the
  null mean uses 200 shuffles (plan choice, for run time); bootstraps stay at 1,000.

Bars:

| control | bar |
|---|---|
| planted step | b2 null-centered interval below 0 in at least 18 of 20 draws |
| planted slope | interval including 0 in at least 18 of 20 draws |
| unplanted (negative control) | interval below 0 in at most 2 of 20 draws (added here) |

A pair that misses any bar is undecided. Informational, not deciding: how often the planted-slope
draws have b1's interval above 0 (the power of the "refuted" arm), and the literal-fit counts.

If fewer than 2 pairs are decidable, report control-failed (undecided by the issue's rule) and do
not score the manuscript for that corpus.

## Decision rule (fixed)

Counts over decidable pairs only (an undecidable pair counts for neither arm).

* supported (a warm-up step): at least 2 pairs have b2 null-centered interval below 0.
* refuted (a steady slope): at least 2 pairs have the interval including 0, b1 > 0 and the b1
  interval above 0.
* mixed: otherwise.
* undecided: fewer than 2 decidable pairs.

IT2a gives the verdict. ZL3b is exploratory and reported beside it. A bin table (mean centered A
indicator by fifth of the line) is exploratory, for description only. D observed is reported as a
check against T1607's ZL3b values (it uses lines of 7+ words and one-t/k-unit words, so it will
not match exactly).

## Runs

`python3 -I -B scripts/t1628_curve.py {twins|control|score} dl results/t1628 {IT2a|ZL3b}`.
Draw order, seeds and sorting do not depend on set order; hash seeds 0 to 4 are tested.
Two identical scored runs must be byte-identical.
