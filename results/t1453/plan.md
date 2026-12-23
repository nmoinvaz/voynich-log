# T1453 plan: recount of T413d

## Sources read before counting

The issue, results/t413d/t413d.md, T413's row in tasks.csv, F440 in findings.csv, and the docstring at the
top of scripts/t413d_page_head.py (docstring only, printed with ast.get_docstring; the report does not
state the rule fully). No T413 code, logs, t413d2.md or other T413 output.

## Parse

- ZL3b-n.txt and IT2a-n.txt from dl/ivtff. Layout is the page header's $L (A or B).
- Text loci of type P (P0, P1, Pb, Pc, Pr, Pt). A paragraph starts at <%> and ends at <$>.
- Loader "logged": {...} deleted with its letters. Loader "kept": braces dropped, letters kept.
  Primary is "logged"; "kept" is reported beside it.
- [a:b] reads a. Inline <...> removed; <-> and <~> break words. '.' and ',' break words.
  Lowercase; every character other than a-z is dropped; empty words are dropped.
- Glyph units: cth, ckh, cph, cfh, ch, sh, then single letters.
- m1 of a line: units in {p, f, cph, cfh} over all units. m2: units over words.

## Pages and lines

- Keep paragraphs of 2+ lines. Keep pages with 2+ of them. Page head: first line of the first kept
  paragraph. Later heads: first lines of the other kept paragraphs. Body: non-first lines of kept paragraphs.
- D = mean over pages of m(page head) - mean m(later heads).
- Null: per draw and page, one of the kept first lines (the true one included) plays the page head,
  the rest are the later heads. 5,000 draws. Null mean = mean of the 5,000 D values.
  p upper = (1 + #{D_null >= D}) / 5001; lower the same with <=.
- The table's three level columns cannot be D's per-page means (B: .058 - .042 is not .012).
  Primary blind reading: pooled over lines (share of all units; units over all words). The mean over lines
  and the mean over pages are printed as alternatives.

## Controls

- Latin: words of dl/bible/Latin.xml verses in file order (lowercase, a-z, v and j as written), poured into
  all paragraph lines of ZL in file order, each line taking as many words as it has.
  Same units and measures.
- Planted: in each page head, round(0.25 * words) positions, at least 1, are replaced by words of 9+ letters
  drawn at random from the same Latin text.
- Controls pass if Latin p upper > .05 for m1 and m2 and planted p upper <= .005 for m2, in A and B.
- Calls per layout: supported if m1 or m2 has p upper <= .005 in ZL and IT2a; refuted if both measures have
  p upper > .05 in both; else undecided.

## Tolerances

- Page counts: exact. Levels and D of Voynich and unplanted Latin: equal at the last printed digit
  (3 decimals).
- Null means and p: |T413 - own| <= 4 * sqrt(SE_t^2 + SE_o^2) + half the last printed digit.
  SE of a null mean = sd(null D) / sqrt(draws). SE of p = sqrt(p(1-p)/draws). SE_t = SE_o * sqrt(own draws /
  target draws). Target draws taken as 5,000 until the code is read, then the count it ran.
  If a p is 0, 1 or the floor 1/(draws+1) in either run, both SEs are sqrt(pbar(1-pbar)/n),
  pbar = (hits_t + hits_o + 1) / (n_t + n_o + 2).
- Planted values depend on which words are planted. The issue states no tolerance for that, so planted page
  head level and D are within 4 * sqrt(2) * sd (over 200 planting seeds) + half digit. Planted p: the
  planting sd of p (same seeds) is added in quadrature to each SE.
- F440 "1.4-1.5x": the ratio of page head to later head level, rounded to 1 decimal, lies in 1.4 to 1.5.

## Deciding rows

Deciding: every value in the 8 rows of the table (pages, three m1 levels, D m1, its null mean, its two p,
the same for m2), the control outcome, the calls for A and B, and F440's copies of them.
Not deciding: F440's T413d2 numbers (words after the first word; share of heads holding p or f) and its
"28 of 709" loader note.

## Decision

Supported if every deciding value matches under the reviewed code's convention (and the logged loader, if
the values need it) and the control outcomes and calls follow. Refuted if one fails under that reading,
with a concrete case. Undecided if a check cannot run.
