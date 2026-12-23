# T1390 plan: independent recount of T162

Written before any count. Read so far: the T162 and T156 sections of `results/t162_169.md` and
`results/t156_161.md`, the task rows for T156 and T162, findings F158 and F164, `STRUCTURE.md`, and
the ZL3b file layout. Nothing from `t162_169.py`, `t156_161.py` or their imports is read or run
until the blind counts are stored (`blind_counts.json`, sha256 in `blind.sha256`).
The solver is not used (`git log -1 --format=%h -- solver` is irrelevant here; VOYNICH_APPROX unset).

## Claim under review

F164: Mantel-Haenszel odds ratio pooled across opening glyphs (strata with >= 20 words each side) is
1.497 in A (95% CI 1.27 to 1.80) and 1.15 in B (1.01 to 1.37). Bar 1.5 with CI above 1. Printed
strata: A 8, B 10. Full-precision values in the file: A 1.4973668853092226, B 1.1515973457595519;
bootstrap bounds A 1.2699408067893223 to 1.7999817037295214, B 1.0124549074416316 to 1.3658975105120872.
The Latin flourish control (OR 109.34) is out of scope and taken as printed.

## What is rebuilt

ZL3b-n (`dl/ivtff`). A and B = pages by `$L`. Per language: line-first words (first word of lines 2+ of
each paragraph), mid-line words, the vocabulary of mid-line words, "rest is a word" for the word
minus its first glyph, strata by opening glyph, the 2x2 tables, the MH pooled OR and its interval.
Table per stratum: rows line-first / mid-line, columns remainder is a word / is not.
MH OR = sum(a d / n) / sum(b c / n), with a = line-first with word remainder, b = line-first without,
c = mid-line with, d = mid-line without. Direction: OR > 1 means line-first remainders are words
more often.

## Blind parse (before reading the reviewed code)

1. Loci: lines `<fNNN[rv]N?.N,MT>` with type T starting `P`; file order. Pages only `f\d+[rv]\d?`
   (so the `fRos` panel is out). A/B from the page header `$L`; other values out.
2. Text: `[a:b]` -> `a`; every `<...>` removed; `<->` and `<~>` act as word breaks (no join);
   `{x}`: two readings, both run: (K) letters kept (the loader after T796), (D) letters deleted
   (the loader when T162 was logged); comma -> `.`. Tokens split on `.`.
3. A token is readable if all a-z; others (with `?`, `'`, `@`, digits) are unreadable.
4. Glyph units: `cth ckh cph cfh ch sh` are one glyph each; any other letter alone.
5. Paragraph start: a P locus whose text has `<%>`, else the first P locus after one ending `<$>`, else
   the first P locus of a page. Line 1 of each paragraph is not line-first (nor in its own stratum).
6. Line-first: the first token of a line 2+ locus, only if readable (an unreadable first token drops
   the unit; no later token takes its place).
7. Mid-line: readable tokens at position >= 2 of any P line, including paragraph line 1 and last words.
8. Vocabulary: set of mid-line words, per language. "Rest is a word": word minus its first glyph,
   non-empty and in the vocabulary. One-glyph words have no remainder and are left out of both sides.
9. Stratum: first glyph unit of the word. Kept if >= 20 line-first words and >= 20 mid-line words.
10. Interval: bootstrap, resampling words within each stratum, 2,000 draws, percentile 2.5 and 97.5 of
    MH OR, `random.Random(1390)`. Own SE per bound: standard deviation of the bound over 20
    independent sets of 2,000 draws (seeds 1391 to 1410). Also, exploratory: the closed
    Robins-Breslow-Greenland interval.

Every convention in 1 to 10 that the report or task row does not state goes in the unstated-steps
table after the reviewed code is read. A blind value that differs because of one of them is an
unstated-step finding, not a failing check; the value is then judged under the reviewed code's
convention, and the blind value stays in `blind_checks.csv`.

## Tolerances (fixed now)

| Kind | Rule |
|---|---|
| Counts (words, strata, 2x2 cells, vocabulary sizes, T156 counts) | equal |
| Shares (T156 table, 1 decimal as printed) | equal after rounding to printed digits |
| MH OR (closed formula) | equal to the printed digits of F164 (1.497, 1.15) and of the table (1.50, 1.15); against the full-precision dict in `t162_169.md` within 1e-9 |
| T156 p (Fisher one-sided, closed) | equal to the printed 2 significant digits |
| Bootstrap bounds (draw-based) | within 4 x sqrt(SE_t^2 + SE_o^2) + 0.005, SE_o as in step 10 and SE_t = SE_o x sqrt(2000 / target draws); target draws and resampling unit are not reported, so until the code is read SE_t = SE_o (equal draws) and the unit is words. The unit and draws are read from the code afterwards and listed as unstated steps |

The 0.005 is half of the last printed digit of the table (2 decimals).

## Deciding rows

- strata counts (A 8, B 10) and which glyphs they are;
- per-stratum 2x2 tables underneath the MH ORs (T162 does not print them; they decide through the OR);
- MH OR in A and B;
- the call: A OR < 1.5 and B OR < 1.5 (so "detachable" fails) -> refuted under T162's rule.

Not deciding, still compared: the T156 table (line-first and mid-line counts and shares, ordinary-word
shares, p), the bootstrap bounds, the table-versus-text rounding of A's OR.

## Which digit decides

A's OR 1.497 sits 0.003 under the bar. The third decimal decides: A is below the bar only if the
unrounded OR is below 1.5, and the table's two-decimal 1.50 would read as at the bar. So the exact
OR is compared to 1e-9, not to two decimals. A bound-based reading (CI upper 1.80 above 1.5) does not
enter the rule; I report it as a note.

## Loader reading

If the logged values reproduce only under (D) letters inside `{...}` deleted, they are judged under (D)
and the (K) values are given beside them. If they reproduce under both, (K) is the committed-loader
reading and (D) is listed.

## Decision rule

`supported` if every deciding value matches and the call follows. `refuted` if one deciding value
fails under the reviewed code's convention, with a concrete case. `undecided` if a check cannot run.
Anything chosen after seeing results is labeled exploratory.
