# T1422 plan: recount of T064

Written before any count. Read so far: issue #1025, results/t064.md, T064's row, F059.

## Counted
For the A and B word tokens of ZL3b-n.txt, word length in glyph units and in EVA letters:
token count, mean, coefficient of variation (CV) and skewness.
The eight languages and Timm are taken as printed.

## Parse (blind pass)
1. Read dl/ivtff/ZL3b-n.txt as UTF-8. Skip lines starting with `#`.
2. A page header `<fN> <! ...>` sets the page's language from `$L=`. Pages without A or B are left out.
3. Every text locus of every type on those pages counts.
4. Inline comments and markers `<...>` become word breaks for `<->` and `<~>`, and are removed otherwise.
5. `[x:y...]` takes the first reading. `{xyz}` keeps the letters xyz.
6. `.` `,` and white space break words.
7. A word is kept only if it consists of a-z alone. Words with `?`, `@nnn;`, `'` or other marks are dropped.
8. Glyph units: cth, ckh, cph, cfh, ch, sh count one each; every other letter counts one.

## Statistics
m_k is the k-th central moment over tokens. CV = sqrt(m2)/mean. Skewness = m3/m2^1.5.

## Tolerance
All values are exact statistics with no random draws. Each must equal the printed value
after rounding to its last printed digit (two decimals). No standard-error allowance applies.

## Deciding rows
- Mean, CV and skewness of A and of B in results/t064.md (six values).
- F059's CV ends .36 and .39 and its skews +.26 and +.11.
- The four verdict lines of the report (outside the language range, within 25% of Timm),
  with "within 25%" read as abs(v - Timm) <= .25 * Timm, and the call "refuted":
  a measure separates only if A and B both lie outside the range and within 25% of Timm.

The printed Voynich unit is not stated in the report. The natural reading is glyph units
("glyphs/letters": glyphs for Voynich, letters for the languages). Glyph-unit values decide;
letter values are reported beside them, unless the reviewed code shows otherwise.

## Decision
supported if every deciding value matches and the call follows; refuted if one fails,
with a concrete case; undecided if a check cannot run. Unstated steps are judged under the
reviewed code's convention, read only after the blind counts are committed and pushed.
If the values need the loader as it ran when logged ({...} deleted), judge under it and
report the committed loader's values beside them.
