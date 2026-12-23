# T1328 plan: recount of T770 (issue #931)

Fixed before any count. Read so far: results/t770/t770.md, README.md, plan.md, notes.md, the rows of
T658, T767, T770 and T1328 in tasks.csv, and F858, F859, F862. No T770 or T767 code or output file
has been opened. Script `scripts/t1328_recount.py`, Python standard library, one process.

## What is counted

On ZL3b-n and IT2a-n (dl/ivtff): the continuing line pairs, the units, the seven-pair total (y>o,
y>d, o>q, d>q, s>q, q>ch, q>sh) of the first, second and third word of the line above against the
opener below, its expectation under the page and page x opener class exchanges, p, the page
bootstrap interval, Currier A and B, each pair, and the power gate.

## Parse steps (blind reading)

1. Page headers give the page and its Currier language `$L`.
2. Keep loci whose locus type starts with P.
3. Remove `<!...>` comments. `<%>` starts a paragraph, `<$>` ends it, a page change ends it.
   `<->` and other drawing marks separate words.
4. `[a:b]` takes the first choice. `@nnn;` and `?` are one glyph each. Braces are dropped, but a
   group holding a rare-glyph code is one glyph.
5. Words split on `.`, `,` and drawing marks. Empty words are dropped.
6. Opening class: ch, sh, cth>t, ckh>k, cph>p, cfh>f, then q, o, d, y, s, t, k, p, f, else other.
7. Continuing pair: two consecutive lines of one paragraph, the upper not the paragraph's first.
8. Unit filters in order: upper first word's class in y, o, d, s, q; a second word among the
   words not starting with `?`; lower line's first word not starting with `?`.

## Statistics

- E is exact: within each stratum, sum over units of the share of stratum lowers that pair with
  that unit's upper word.
- p: 10,000 shuffles of the lower openers within stratum, Random(1328), (1 + draws >= O)/10,001.
  The exact p from the permutation distribution is printed beside.
- Interval: 2,000 resamples of pages with replacement, Random(1328), sum O / sum E under each
  exchange's own E, 2.5 and 97.5 percentiles.
- Gate: 200 copies (T770 used 20), lowers shuffled within page. Goal from Binomial(n, 1.31 E/n),
  n units, E page expectation. A goal at or below the copy's total leaves it. Otherwise swap two
  lowers within a page, drawn at random among swaps that raise the total, until the goal is met.
  Detected: exact p < .05 and O/E > 1 under page only, and under both. False: the unplanted copy
  under both. Counts are compared as rates.

## Tolerances

- Counts, E, O/E and anything else computed without draws: the recount, rounded to the printed
  digits, equals T770's.
- Draw-based (p, interval bounds, null sd, cut, gate means and rates): |T770 - recount| <=
  4 x sqrt(SE_target^2 + SE_own^2) + half the last printed digit (issue #931 rule). SE_target is
  computed at T770's draw count from my own spread. The 3 SE limit (own SE only, plus half digit)
  is printed beside, for information, and does not decide.
  - p: sqrt(p(1-p)/N) at the exact p.
  - interval bound: spread of the order statistics at rank q B +- sqrt(B q(1-q)), halved.
  - null sd: sd/sqrt(2N). Cut: sqrt(.05 x .95/N) / P(total = cut).
  - gate means: sd/sqrt(copies). Gate rates: sqrt(r(1-r)/copies) at my rate.

## Deciding rows

- Both readings: the unit table (pairs, three drop counts, units, pages).
- Both readings, A and B together: control and second word under both exchanges (O, E, O/E,
  interval, p); gate detected under both and Completed.
- F862's numbers.

All other rows (A, B, third word, per pair, other gate columns, prose figures) are reported and do
not decide.

## Verdict (issue #931)

supported: every deciding value matches and T770's call (glance holds, by its order void,
untestable, carries, glance holds, undecided) follows from my values. refuted: a deciding value
fails under the reviewed code's convention, with the concrete case. undecided: a check cannot run.
A step T770 leaves unstated is judged under the reviewed code's convention, read only after my
blind counts are pushed, and listed in unstated.csv.
