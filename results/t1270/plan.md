# T1270 plan: independent recount of T759

Issue #873. Written before any count. Inputs: `results/t759/plan.md`, `README.md`, `t759.md`,
finding F851, and `dl/ivtff/ZL3b-n.txt`, `IT2a-n.txt`. The data was looked at only for the kinds
of markup it uses. Python standard library, one process at nice 10. Script: `scripts/t1270_recount.py`.

## Blind parse choices (natural readings)

* Text loci are those of type P (P0, P1, Pb, Pc, Pr, Pt), in file order.
* `[a:b]` keeps the first reading. `{}` braces are removed. Comments and `<...>` tags are removed;
  `<->` and `<~>` break words. Words split on `.` and `,`.
* A readable word is made of a-z only. Others (`?`, `@nnn;`, `'`, capitals) are dropped.
* A paragraph starts at `<%>` and ends at `<$>`.
* A pair is two consecutive P loci on one page, upper without `<$>`, lower without `<%>`, both with
  a readable word. The words are the last readable word of each.
* First-glyph classes: q, C (ch), H (sh), o, d, y, s, t, k, p, f, X (anything else).
* Last glyph: a final `ch` or `sh` is one glyph, else the last letter; classed the same way.
* Near: the two lines' readable word counts differ by at most one.
* Gate plant: from a fresh exchange, swap two lower words on one page, chosen at random, when the
  swap raises the seven-pair total; repeat until the goal. Fails only if no swap can raise it.
* Detected: planted total reaches the cut, the smallest total with (1+#null draws >= t)/10,001 < .05.
  The null is the same for every within-page copy.

## Counts

Both readings; all, near, far and last-glyph unit sets: line pairs, pages with a pair, O and exact E
for the seven pairs and in total, O/E, p (10,000 exchanges), interval (2,000 whole-page bootstrap
draws), same-class O and E per class and total. Gate: exact E, plant probability 1.37 E/n, null sd,
cut, plants completed, detected and false positives. Bootstrap uses `random.Random`, since numpy's
`default_rng(759)` is outside the standard library.

## Tolerances

Exact values (line pairs, pages, O, E, O/E, class counts, plant probability) match exactly at the
printed precision: my value rounded to T759's digits equals T759's. Draw-based values match if
|T759 - mine| <= 3 SE + h, where h is half of T759's last printed digit (0 for integers).

| Value | mine (centre) | SE |
|---|---|---|
| p | 10,000 exchanges, Random(759) | sqrt(p(1-p)/10,000) |
| interval bound | mean of that percentile over 50 batches of 2,000 bootstrap draws | sd across the batches |
| null sd | sd of the 10,000 draws | sd/sqrt(20,000) |
| cut | cut from the 10,000 draws | sd of the cut across 20 batches of 10,000 |
| detected, false (of 20) | 20 x rate over 2,000 plants or copies | sqrt(20 r(1-r)), r that rate; h = 0 |

The SE is for one estimate, as the rule words it, not for the difference of two.

## Deciding rows

In both ZL3b and IT2a:

* primary: line pairs, pages, total O, total E, O/E, interval low and high, p;
* gate: line pairs, exact E, detected of 20, gate testable;
* near-length lines: line pairs, total O, total E, O/E, p (named in the hypothesis);
* the verdict call under T759's table.

Every other number in F851, `t759.md` and `README.md` is checked and reported but does not decide.

## Rule

supported if every deciding value matches under the reviewed code's parse convention; refuted if one
fails under that reading, with a concrete case; undecided if a check cannot run. Blind counts are
committed and pushed before any T759 or T658 code is read. A parse step on which that code differs
is listed in `unstated.csv` with its effect, and the judged run follows the code.
