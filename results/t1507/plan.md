# T1507: recount of T711

Written before any count. Sources read: results/t711, results/t704, results/t680, the T711, T704 and
T680 rows of tasks.csv, F801, F765, F786, and the one-line docstrings of scripts/t711_gaps.py,
scripts/t704_first.py and scripts/t680_spaces.py. No code of those scripts or their imports.

## What is counted

For ZL3b-n and GC2a-n, per reading:

* Lines: IVTFF loci of type P on pages with $L A or B and a numeric folio. A line holding <%> opens
  a paragraph and is left out. A line holding <$> ends one and is left out. A line needs at least
  four readable pieces (split at . , and drawing breaks).
* Parsing: <!...> comments, <%> and <$> removed. <-> and <~> split like a period. [a:b] reads a.
  ZL braces keep their letters (the committed loader, as described by the brief); the pass with
  brace contents deleted is reported beside it. ZL apostrophes are dropped and letters lowercased.
  A piece with any other character (?, @NNN;) is unreadable. A GC piece is unreadable only with ?.
* GC glyphs: one v101 character or @NNN; code is one glyph. y = 9 or (, t = k, o = o or A,
  d = 8 7 6 &, q = 4, ch = 1, s = s t $. Mapping from first-character alignment with ZL.
* ZL glyphs: cth ckh cph cfh ch sh, else one letter.
* Tokens: comma-linked pieces joined, periods and drawing breaks separate. A token with an
  unreadable piece is dropped without promoting its neighbor. The last token of a line is left out.
  Lines with fewer than two tokens are ignored. Token 1 is the opener, the rest are internal.
* Eligible at glyph n: the initial is the class (y, t, y+t, o, d, q, ch, s) and the token has more
  than n glyphs. Marked: a comma falls right after glyph n.
* Mantel-Haenszel OR by page, sum(a d/n)/sum(b c/n). Informative page: has opener and internal
  tokens and both outcomes.
* Exchange null: within page, the number of marked openers is drawn without replacement;
  Random(711) per cell, 10,000 draws, p = (1 + #[OR* >= OR])/10001.
* Interval: 2,000 whole-page resamples of the pages with eligible tokens, Random(2711) per cell,
  nearest ranks ceil(.025 m) and ceil(.975 m), 0/0 draws omitted and counted.
* Gate (y+t, glyph 1): Random(1711), 20 exchanged bases; from each, swap a marked internal with a
  plain opener within page in random order toward OR 2, stop at the first crossing, take the nearer
  side (ties: earlier). Detection: 2 bracketed and p < .05. Pass: at least 16 of 20.
* Call: gap if every testable reading has OR > 1 and p < .05; no gap if every testable reading's
  interval includes 1 and OR < 1.5; untestable if none is testable; else mixed.

## Deciding rows and tolerances

Deciding: every value in F801, the README table, tables.md (beside rows included) and the gate
detection table, the gate outcome per reading and the call. The twenty per-trial gate rows per
reading are single random draws and are reported, not deciding.

* Token, mark, line, page and informative counts, rates and OR: exact at the printed digits.
* p: 4 sqrt(SEt^2 + SEo^2) + half the last printed digit, SE = sqrt(p(1-p)/N), N = 10,000 (or the
  count the target's code ran). At 0, 1 or the floor in either run, both SE from
  pbar = (hits_t + hits_o + 1)/(n_t + n_o + 2).
* Interval ends: same formula, SE of a bootstrap quantile = (x[r+s] - x[r-s])/2 from the recount's
  own sorted draws, s = round(sqrt(m q (1-q))), used for both runs. An infinite end matches only
  an infinite end unless the quantile ranks r +- 4 sqrt(2) s of the recount include the other.
* Omitted draws and gate counts (target-reached, false, hits): as p, on the share of 2,000 or 20
  draws, pooled at 0 or 1, scaled back to a count, plus 0.5.

Verdict (issue #1110): supported if every deciding value matches and the gate outcomes and the call
follow; refuted if one fails; undecided if a check cannot run.

Steps T711 leaves unstated are taken as above for the blind pass. After the blind counts are pushed,
the reviewed code's conventions replace them and the judgment is made under those.
