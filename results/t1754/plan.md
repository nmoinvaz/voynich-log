# T1754 plan: recount of T760 (F852)

Written before any count. Sources read: results/t760/README.md, plan.md, finding F852, issue #1360.
Python standard library, one process at nice 10. Inputs: ZL3b-n.txt and IT2a-n.txt.

## Parse

1. Page header `<fN> <! ... $L=A|B ...>` gives page and language. fRos is left out (README, Limits)
   and added back only for the README's fRos sentence.
2. Loci of type P (`@P +P *P =P`, any subtype). A line containing `<%>` starts a paragraph.
3. Head: the line with every `<...>` removed, first non-empty piece split on `.` and `,`.
4. Bracketed readings `[a:b]` give a. Braces are removed and their letters kept.
5. First glyph: `cph cth ckh cfh` is G; `p t k f` their own class; `@NNN;`, alone or as `c@NNN;`,
   is G if NNN is in the plan's list, else N; `?` has no class; anything else N.
6. Pairs are consecutive paragraphs on one page with both heads classed. An unclassed head keeps
   its place; only classed heads are exchanged, among classed places.

## Values

- O, pairs: counts. E: exact, sum over pages of pairs x P(two distinct heads match).
- p: 10,000 exchanges, (1 + #{|O* - E| >= |O - E|}) / 10,001, Random(760) per group. Exchanges are
  drawn from each page's exact distribution of the same-class count.
- Interval: 2,000 page draws over pages with a pair, Random(760), percentiles at ranks 50 and 1950.
- Gate: page arrangements weighted lambda^s, s the page's same-class pairs; lambda by bisection so
  expected O = 1.3 E. 20 copies, Random(7601), each tested as above. Detected: O/E > 1 and p < .05.
  Untestable if fewer than 16, or if 1.3 E exceeds the ceiling (sum of page maxima).
- Movable pages (page max s above min s): their ceiling and the gate run on them alone.
- Beside: recto and verso; first pair under the page exchange; pairs from paragraph 2 on with those
  heads exchanged among themselves; class shares of first and later heads (classed heads, all pages);
  6 by 6 O and E; with fRos; heads whose first word holds `@`, `?` or `'`.

## Tolerances

- Counts, pairs, E, O/E, ceilings, page numbers, shares: exact to the last printed digit.
- p: 4 sqrt(SE_t^2 + SE_o^2) + half the last digit, SE = sqrt(p(1-p)/10,000). At 0, 1 or the floor
  in either run both SE use pbar = (hits_t + hits_o + 1)/(20,002).
- Interval ends: same form; SE of each end is its standard deviation over 100 further seeds of the
  2,000-draw bootstrap, used for both runs.
- Detected copies k of 20: same form on k/20 with n = 20, times 20, plus .5 count. At 0 or 20 in
  either run both SE use pbar = (k_t + k_o + 1)/42. The target's draw counts are taken from its
  plan and corrected to what its code ran, once read.

## Deciding rows

Currier A and B, ZL and IT2a: pairs, O, E, O/E, interval ends, gate count and outcome, call, where
F852 or the README table print them; ZL B p; "A is untestable" with ZL A's ceiling 1.29.
All other numbers are compared and listed, not deciding.

## Call and verdict

Call per the T760 plan: untestable if the gate fails; match if O/E > 1 and p < .05; avoid if
O/E < 1 and p < .05; independent if the interval lies within .8 to 1.25; else mixed.
supported: every deciding value matches and gates and calls follow. refuted: a deciding value fails,
with the case. undecided: a check cannot run.

## Controls and abstaining

The gate (planted 1.3) is the positive control and is printed before any observed count. No
manuscript score is given for a group as a call if its gate fails. Unstated steps are compared with
the reviewed code only after the blind counts are pushed, listed in unstated.csv, and judged under
that code's convention.
