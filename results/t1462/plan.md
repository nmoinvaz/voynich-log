# T1462 plan: recount of T418e and T422a

Written before any count. Read so far: issue #1065, results/t418e/t418e.md, results/t422a/t422a.md,
the T418 and T422 task rows, findings F453 and F479, and, because neither report states the rule
fully, the module docstring only (not the code) of the two reviewed scripts, extracted with `ast`.

## What is counted

- T418e table: pairs, last-glyph O/E and z, length O/E and z for 6 control rows and 12 Voynich rows.
- T422a control table: q, O/E_0 - 1, peak, positive runs, for 6 rows.
- T422a Voynich table: every column of its 12 rows.
- Control outcomes, layout calls, and the figures in the notes and in F453 and F479.

## Parse (blind pass)

- ZL3b-n.txt and IT2a-n.txt from ~/Source/voynich-log/dl/ivtff. Layout is the page's `$L` (A or B).
- Lines are every `P*` locus. `<%>` opens a paragraph and `<$>` closes it. A line with `<->` has a
  drawing gap and takes part in no pair.
- `<!...>` comments and other `<...>` tags are removed. `[a:b]` reads a. `{...}` is deleted with its
  letters (the logged-era loader). The loader that keeps the letters is run beside it.
- Words split on `.` and `,`. Letters are lowercased. `'` is dropped. `?` and `@n;` are one glyph each.
- Glyph units: cth, ckh, cph, cfh, ch, sh, else one character.

## Pairs and null

- Above: the previous P line of the page in the same paragraph. Lower word neither first nor last.
  Upper word covers the offset of the lower word's last unit, offsets counted in units with no
  space. The upper word is neither first nor last.
- two_up: two lines above, same paragraph. other: line i-3 of the page, else i+3.
- Strata: (page, int(5 i / n) of the lower word, line index in page mod 2). Lower words are permuted
  among all candidate slots of a stratum, then the filter is applied. 1000 permutations.
- T418e filter: different words and different first units. T422a F1 adds: not within one edit.
- T422a offsets: upper word j+d, d in -3,-2,0,2,3, each needing its own upper word to be a middle word.
- Peak null: per permutation r_0/m_0 - mean(r_d/m_d). z = observed peak / SD of that.
- Quire halves: the layout's quires in folio order, alternately. Same-first stratum: different words,
  same first unit, not within one edit. dLOR: log odds ratio of first-match by last-match, 0.5 added
  to each cell, over different non-near pairs, minus the null mean.

## Controls

- Bibles: verse words of Latin.xml and German.xml, lowercased, letters only, poured from the start
  into the ZL line lengths of each layout, one letter per unit.
- Latin plant: each above-slot lower word is replaced with probability 0.02 by a Latin token ending in
  the upper word's last letter.
- T422a: middle words of ZL lines shuffled within page; 10 runs, 100 permutations. p0 is that run's
  observed F1 match rate. q = 0.05 p0 / (m - p0), m = 1 for glance, m = mean share of the upper
  line's middle words ending like the upper word for line-mix. Replacements come from the page's
  words of equal length, ending in the target unit, first unit unlike the upper word's, not within
  one edit of it. Lines are processed top to bottom.

## Tolerances

- Pair counts, calls and outcomes: exact.
- Draw-based values (O/E over a permutation mean, z, peak, dLOR, q, control means and counts):
  |target - own| <= 4 sqrt(SE_target^2 + SE_own^2) + half the last printed digit.
- SE_target = SE_own sqrt(N_own / N_target). N is taken as 1000 (Voynich, T418e) and 10 runs by 100
  (T422a controls) until the code is read.
- SE of O/E: O/E SD(null) / (mean(null) sqrt N). SE of z: sqrt((1 + z^2/2) / N). SE of peak: delta
  method over the permutation rates. SE of dLOR: SD(null) / sqrt N.
- Latin plant rows add the spread over 20 plant seeds (200 permutations each) in quadrature to each SE.
- T422a control means and q: SD over the 10 runs / sqrt 10. Counts k/10: sqrt(p(1-p)/10); at 0 or 1
  in either run, the pooled pbar = (hits_target + hits_own + 1) / 22.
- Figures in notes marked "about" are matched to the rounding they print.

## Deciding rows

Deciding: what the two fixed rules use. T418e pair counts, last-glyph O/E and z (all 18 rows), its
control outcome and layout calls. T422a control O/E_0 - 1, peak, positive runs and outcomes; Voynich
pairs, n, peak and z peak (all and quire halves), and layout calls. These are deciding although the
findings call the B values exploratory.

Not deciding: the length columns, q, O/E at each d, the T418e-filter column, the same-first stratum,
dLOR, the notes, and figures that only restate others in F453 and F479.

## Verdict

supported if every deciding value matches and the control outcomes and calls follow. refuted if one
fails, with the case. undecided if a check cannot run. A step the reports leave unstated is settled
after the blind pass is committed, by the reviewed code's convention, and listed in unstated.csv.
