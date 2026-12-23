# T1449 plan (written before any count)

Recount of T118 (F115) and T121 (F118). Python standard library, one process.

## Data

- Macer: `research/2026-11-18-opcheor-paralleles/latin/vers.tsv` in the voynich-research
  checkout, column `texte_edite`, one row per verse, paragraph = column `notice`.
- Hymns: `~/Source/voynich-log/dl/verse/hymni.html`.
- Voynich: `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt`.

## Parse

- Latin words: lowercase maximal runs of letters.
- Macer 8-word cuts: the whole verse word stream cut into 8-word lines, last short line
  kept, 30 cut lines to a paragraph (chosen because the report's 1,746 lines and 1,687
  pairs leave 59 breaks).
- Hymns: drop the menu table, headings (font size 5) and italic source notes. A line is a
  piece between `<BR>`, `<P>` or newline tags that has a word. Pages are 30 consecutive lines.
- Voynich: paragraph loci (type P). A and B from the page header `$L`. Drop `<...>` and
  `@nnn;`, take the first reading of `[a:b]`, split on `.` and `,`, drop words with `?`.
  Two readers: letters inside `{...}` kept (committed) and deleted (as logged).

## Measures

- First and last symbol information: I(symbol; place) / H(symbol) over all words, place =
  first, middle or last word of the line.
- Edge coupling: MI(last letter of word, first letter of next word) minus the mean MI over
  shuffles of the second letters. Across pairs: last word of a line and first word of the
  next in the same paragraph. Within pairs: subsamples of the across-pair count.
  Kept = across excess / within excess. Blind pass: 20 within subsamples, 100 shuffles
  for every MI baseline, seed 1449.
- Near-identical pairs: line pairs on one page with word-set Jaccard >= 0.5, summed over
  pages. 100 shuffles of the page's words keeping line lengths. Ratio = real / shuffle mean.
  p = (1 + shuffles >= real) / 101.

## Tolerance

- Counts, and information values: exact to the last printed digit.
- Coupling kept: exact if the reviewed code uses no draws. If it draws, within
  4 sqrt(SE_t^2 + SE_o^2) + half the last digit (0.5 point); SE_o = sd of one run's kept
  over 40 seeds, SE_t = SE_o sqrt(own draws / target draws).
- Shuffle mean: within 4 sqrt(SE_t^2 + SE_o^2) + half the last digit; SE_o = sd/sqrt(100),
  SE_t = SE_o sqrt(100 / target draws), target draws 100 until the code is read.
- Ratio: same rule, SE by the delta method (ratio * SE_mean / mean), plus 0.005.
- p: SE = sqrt(p(1-p)/n). Where p is 0, 1 or 1/101 in either run, both SE from
  pbar = (hits_t + hits_o + 1) / (n_t + n_o + 2). Plus half the last digit (0.0005;
  0.005 for F118's 0.33).

## Deciding rows

Every number in the T118 and T121 tables of `results/t117_122.md` and in F115 and F118,
plus the outcomes: T118 verse-like (last info >= 1.0% and kept <= 50%; not if >= 80%),
hymn control passes (ratio >= 1.5 with p < 0.01), T121 undecided (refrain-like if A or B
>= 1.5x with p < 0.01; refuted if both < 1.1x).

## Rule

Supported if every deciding value matches and the control outcome and both calls follow;
refuted if one fails under the reading above (reviewed code's convention for unstated
steps, logged-time loader if only it reproduces), with a concrete case; undecided if a
check cannot run.
