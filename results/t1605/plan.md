# T1605 plan: blind recount of T673 (issue #1208)

Written before any count.

## Read so far

- Issue #1208, `early/2026-12-18-scratchpad/base60_result.md`, the T673 row in `tasks.csv`, F752 in
  `findings.csv`. A tasks.csv search also printed the start of the T1516 and T1605 rows, which
  repeat F752's values.
- A search for the word "Apulei", meant to skip the scratchpad, did not skip it. It listed file
  names only (base60.py, spaces.py, spaces_result.md, t655_build.py, t1516_check.py among them).
  No content of those files was printed or opened.
- I do not remember T673's code.

## Run

- `python3.14 -I -B scripts/t1605_count.py`, standard library only, one process, `nice -n 10`,
  on the macmini. The issue names surface-laptop-4 and Python 3.10. The coordinator assigned this
  machine and 3.14.
- Two runs, compared with `cmp`. `-I` leaves the hash seed random, so the pair also tests
  order dependence.

## Inputs

- Voynich: `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt`.
- Latin: Apuleius is not in `dl`. I use the local file
  `~/Source/voynich-research/voynich_phase28/sources/apuleius.xml` (Metamorphoses, TEI), sha256
  `9267388b224ba0609fbe3b23a04b51b7e93691f94daa6a0f338dcae4fdfd25d3`. Nothing else in that
  folder is opened.

## Blind parse steps

Voynich:
1. Keep locus lines (`<page.n,...>`), every locus type. Drop `#` lines and page headers.
2. Remove `<!...>` comments. `<->` breaks a word. Remove every other `<...>` tag.
3. `[a:b:...]` becomes `a`. `{xyz}` becomes `xyz`. Remove `@nnn;`.
4. Split on `.`, `,` and white space. Drop words holding `?`.
5. Lowercase, keep a to z only, drop empty words.

Latin:
1. Text of `<body>`, `<note>` elements dropped, other tags become spaces, entities decoded.
2. Lowercase, strip diacritics (NFD), words are runs of a to z. First N words.

N is the Voynich word count. F752 puts it at 37,958.

## Blind table construction (guesses; the report and rows do not state it)

- Mean motion: n * daily rate mod 360 for n = 1..N, four base-60 digits (degrees // 60,
  degrees % 60, minutes, seconds), truncated. Ptolemy's rates: sun 0;59,8,17,13,12,31,
  moon 13;10,34,58,33,30,30.
- Sine: arguments 0;1 to 90;0 in 1' steps (5,400 rows). Each row gives the argument (degree,
  minute) and 60*sin (whole, minute, second), rounded to the second.
- One sign per digit: each digit value is its own glyph. Letter numerals: a tens letter and a
  units letter, plus a zero letter. Wedge tallies: one corner wedge per ten, one upright per
  unit, plus a zero sign.
- Digit = word, or whole number = word (the digits' glyphs joined). Mean motion takes the first
  N words. Sine takes all.

## Measures

- Types; share of types seen once; share of words in the top 10 and top 60 types; mean glyphs
  per word; distinct glyphs.
- H1: entropy in bits of the glyphs. H2: entropy of the next glyph given the current one,
  pairs inside words only, 0 when there are no pairs.
- Same word twice: equal adjacent pairs / (words - 1).
- Table ranges: min and max over the 18 versions. H2 range also without the versions whose
  words are all one glyph long.

## Tolerances

- Counts match exactly. Decimals and percentages match when mine rounds to the printed figure.
- If T673's code draws at random (none of the report's columns suggests it), a drawn value
  matches within 4*sqrt(2)*sd plus half the last printed digit, where sd is over 200 of my own
  draws of the same size.
- A share at 0 or 1 in either run takes its SE from the pooled value,
  pbar = (hits_target + hits_own + 1)/(n_target + n_own + 2).

## Steps the report leaves unstated

The blind results are pushed as they come. Then I read T673's code, list each step the report
leaves unstated in `unstated.csv` with its effect, and judge under the code's convention. My
code stays independent. If the logged values reproduce only with the loader as it ran when T673
was logged, I judge under it and report the committed loader's values beside them.

## Deciding rows and verdict

Deciding: every number in F752 (Voynich types, top 10, H2, same word twice; Latin the same
four; table top-10 range and H2 range; type range for digit = word; type range and share seen
once for whole number = word; 18 versions; samples of 37,958, 27,000 and 10,800), plus:
- gate V: Voynich top 10 and H2 both inside the table ranges;
- gate L: Latin top 10 and H2 both inside the table ranges;
- call: V and L both true gives control-failed.

The other cells of the report's table are checked and listed, but do not decide.

- supported: every deciding value matches and the gates and call follow.
- refuted: a deciding value fails, shown with a concrete case.
- undecided: a deciding check cannot run.
