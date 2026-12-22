# T733 · aiin itself, or the glyph before it?

Plan for [#336](https://github.com/nmoinvaz/voynich-log/issues/336). Fixed before the gate and before any observed
value.

## Samples and units

T725's First sample and units through its `load`: continuing lines of at least 4 readable words, ZL3b-n primary,
IT2a-n and GC2a beside, A and B apart, B deciding. The first glyph is the one T725 sets aside. The unit is what T725
reads from the rest.

## Strata and null

A stratum is a first glyph carried by at least 30 opening words of the cell. On each line, the opener's stratum-mates
are the line's words with the same first glyph, the opener included. A line whose opener has no other stratum-mate is
dropped and counted.

T632's null inside the stratum: the opener is any of its k stratum-mates with equal chance, so it carries the unit with
probability a/k, where a of them carry it. Per stratum the report gives opens O, expected E = sum of a/k, O/E and the
exact two-sided p (T685's `distribution`, T725's `p`).

Pooled ratio: Mantel-Haenszel over strata, each stratum comparing its openers with an equally large group drawn by the
null. With equal group sizes this is sum O / sum E. The interval is 2,000 whole-page draws, Random(733), 2.5th and
97.5th percentiles.

## Power gate

Per reading and section, for aiin. Each of 20 trials (Random(733), restarted per cell and unit):

1. On every kept line, redraw the opener among its stratum-mates. The gate is handed each line's stratum-mates sorted,
   so it reads which first glyph opened the line and never which unit did.
2. In each stratum add round(0.5 × E) openers carrying the unit (halves up), by exchanging the opener with a
   stratum-mate that carries it, on lines chosen without replacement among those whose opener lacks it. A stratum with
   too few such lines makes the trial a miss.
3. Found means the pooled ratio's interval lies above 1.

Testable needs 16 of 20. Trials found before planting are counted as noisy.

## Verdict

On the three B readings, in this order:

1. No verdict if none is testable.
2. Unit habit if the aiin interval lies above 1 in all three.
3. First-glyph habit if every testable reading's interval includes 1 and its point is under 1.2.
4. Else mixed.

## Beside

- `or` and `ol` the same way, each with its own gate.
- The reverse: strata are closing units carried by at least 30 openers, "no unit" counting as one, and the targets are
  first glyphs. Pooled ratios for every first glyph that has at least 30 openers, B and A.
- Coverage: for each cell, the opens of the unit on the kept lines and on all lines, and the whole-line ratio (T725's)
  on exactly the kept lines. A stratified ratio near 1 answers the question only if the whole-line ratio on those lines
  is still high.
- A line-matched Mantel-Haenszel ratio, each line its own stratum, opener against its other stratum-mates:
  sum o(k−1)/k over sum (a−o)/k. Same page draws. It leaves the opener out of the comparison, so it sits further from
  1 than sum O / sum E. The verdict does not use it.

## Controls

- With all words in one stratum the code must give T725's opens and expected counts for aiin, or and ol in all six
  cells.
- On a toy line set, every possible opener: the line-matched numerator and denominator have the same mean, and exact p
  matches enumeration.
- Each plant keeps every line's words and the opener's first glyph.
- Verdict boundary fixtures and a page-weighting check on the bootstrap.
