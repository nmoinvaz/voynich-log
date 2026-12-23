# T1439 plan: independent recount of T275 (written before any count)

## Sources read before this plan
results/t275.md, the T275 row, the T274 row (T275's parent; it names "T253 features" and
"median overdispersion"), finding F277, issue #1042. No T275 or T274 script or other output.

## Parse (blind pass)
1. dl/ivtff/ZL3b-n.txt, pages with $L=B, file order taken as folio order.
2. Loci of type P (any subtype). Drop a line that carries <%> (first line of a paragraph).
3. Remove <!...> comments, <%>, <$>. <-> and <~> split words; '.' and ',' split words.
   [a:b] takes a. Letters inside {...} are deleted (loader as logged) and, separately, kept.
4. Words holding '?' are dropped. @nnn; stays inside its word as one unseen sign.
5. All pages joined into one stream, cut into consecutive 24-word blocks; the tail is dropped.

## Measure (blind pass; T275 does not name it)
Features: for each EVA letter, the number of words in a block that hold it (letters with a
word share from .05 to .95). For two blocks, (k1-k2)^2 against its exact value under a
shuffle of all block words, 2 n p (1-p) N/(N-1), n=24. D(s) is the median over features
of mean observed / expected. 3000 pairs (i, i + s/24) drawn with replacement, seed 275.

## Fits
Weighted least squares, weight = pairs (3000 at each s). log-linear D = a + b log10 s;
split slopes on s <= 384 and s >= 384; one scale N + A(1 - exp(-s/C)) with C on a log grid;
two scales as the sum of two such terms. Scale-free if RSS_log <= 0.5 RSS_one and the two
split slopes differ by at most 50% of their mean.

## Controls
The row names a generator ("recreation, German, T250 habits, seed 7, window sigma 1") that
the allowed files do not define. The blind pass does not build ONE or MULTI. They are built
after the counts are committed, from the reviewed code's convention, written here anew.

## Tolerances
- Exact counts and calls (scale-free yes/no, control pass/fail): exact.
- Every draw-based value (D, slopes, RSS, fitted C): |T275 - own| <=
  4 sqrt(SE_target^2 + SE_own^2) + half the last printed digit. SE_own is the standard
  deviation of the value over 200 independent pair-draw seeds; SE_target =
  SE_own sqrt(own draws / target draws), with the draw count the target's code ran.
  Fitted C values go through the same rule on C itself.
- F277's "about 126 and 3,200 words" is compared with the two-scale C1, C2 rounded to the
  printed places. "About a dozen B pages" and "controls top out near 1.2" are not deciding.

## Deciding rows
All 30 D values; per-tenfold slopes, split slopes, both RSS, one-scale C and two-scale
C1, C2 for the three texts as printed in results/t275.md; the repeats of these in F277;
the three scale-free calls; the two control outcomes.

## Decision
supported if every deciding value matches and the control outcome and calls follow;
refuted if one fails under the reading with the reviewed code's conventions, with the case
named; undecided if a check cannot run. Where logged values need the loader as logged
(braces deleted), judge under it and report the committed loader's values beside them.
