# T1574 plan: recount of T112 and T114

Written before any count. Sources read: results/t109_112.md, results/t113_116.md,
results/t108.md, the T108, T112, T114 rows, F109, F111, issue #1177, and the data READMEs.

## What is counted

1. Voynich A and B: unit counts, repeat ratios at lag 1, lag 2, mean of lags 3 to 10.
2. Chant (CantusCorpus, sung words and neumes): the same ratios at q = 0, 0.1 ... 1.0,
   the q that brings lag 1 to 1.25, and the ratios there.
3. The raw Voynich A-B range and the range widened by 15% of each bound.
4. compare8's eight measures for Voynich A, B and thinned chant at the matched rates.

## Parse steps of the blind pass (natural readings)

- Voynich: dl/ivtff/ZL3b-n.txt, Currier language from the page header, all loci,
  words split on "." and ",". Inline comments and tags removed; {...} letters deleted;
  [a:b] takes a; words holding "?" dropped.
- Chant: dl/cantus/csv/chant.csv in file order, chants with a volpiano field. Notes are
  8, 9, a-h, j-s; upper case (liquescent) is lowered; every other sign except "-" is dropped.
  Sung word: split on "---". Neume: split on any run of "-". First 600,000 units.
- Merge: a note equal to the note before it in the same chant is dropped with
  probability q, across unit boundaries. Empty units are dropped.
- Repeat ratio: the unit stream is cut into 300-unit pages. Share of equal units at
  lag d within a page, over the share expected for two units drawn without replacement
  from the same page. Mean 3-10 is the mean of the eight ratios.
- q: bisection on [0,1] with one fixed set of draws per note.

compare8's eight measures are named in the report only by column heading. Their
definitions are not stated, so they are not part of the blind pass. They are taken from
the reviewed code after the blind counts are committed.

## Tolerances

- Exact values (unit counts, all values with no random draw, including Voynich values
  and q = 0 and q = 1 rows): equal at the last printed digit.
- Draw-based values (anything after a random merge with 0 < q < 1, the matched q,
  and any shuffle): |T112 - recount| <= 4 sqrt(SE_target^2 + SE_own^2) + half the last
  printed digit. SE of one draw is the standard deviation over 20 merge seeds.
  SE_target = SD / sqrt(n_target), SE_own = SD / sqrt(n_own), with n the number of draws
  behind each printed value: n_own = n_target, the count the reviewed code ran
  (1 until the code is read).
- A share at 0 or 1 in either run: SE from the pooled value as the issue states.
- Set or dict order dependence: hash seeds 0 to 4, judged by the spread.

## Deciding rows

- Voynich lag 2 and mean 3-10 bounds (raw and widened).
- word and neume: matched q, lag 1, lag 2, mean 3-10 at it.
- Every cell of the T114 table and both agreement counts.
- Outcomes: lag 2 and mean 3-10 inside the widened range, outside the raw range
  (T112 undecided); scores 4/8 and 2/8, at most 4 of 8 (T114 refuted).

The q sweep rows are compared and reported but do not decide.

## Decision rule (issue #1177)

supported if every deciding value matches and the gate outcomes and calls follow;
refuted if one fails, with the case; undecided if a check cannot run.
Where the logged values reproduce only with an older loader, judge under that loader
and report the committed loader's values beside them.
