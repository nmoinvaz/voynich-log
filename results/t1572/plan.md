# T1572 plan: recount of T097 (stream rho)

Written before any count.

## Read before counting

Issue #1175, results/t095_100.md, scripts/datatypes_screen_result.md (T003 report), the T097 and
T003 rows of tasks.csv, F094 and F003. The T095 row was also printed by the row search (it names
the sample: 30k words from chants of at least 8 words). Docstrings only, printed with the
header-only command: scripts/t095_100_battery.py, vx.py, mx.py, datatypes_screen.py. The mx.py
docstring gives the Volpiano symbols and break marks. The Cantus README and CSV header, and the
first lines of the ZL file.

## Parse steps (blind)

1. Chants: dl/cantus/csv/chant.csv, rows with a volpiano field. Words split on runs of 3 or more
   hyphens, syllables on 2, neumes on 1. Glyphs are the pitches 9 a-h j-s, upper case folded;
   every other symbol is dropped. Empty units are dropped.
2. Eligible chants have 8 or more non-empty words. Shuffle them in file order with
   random.Random(1) and take chants until the word total reaches 30,000. One chant is one page.
3. Breaks: 3, 4, 5 are barlines, 7 a staff break, 77 a page break, 6 missing music. An
   across-unit pair is two adjacent units of one chant with none of these between them.
4. Voynich: dl/ivtff/ZL3b-n.txt, paragraph loci (type P), language from $L in the page header.
   Inline comments and tags removed, [a:b] takes a, braces removed with letters kept, words split
   on '.' and ','. Glyphs are EVA letters. Words with '?' are dropped. Pairs stay within a line.
5. Timm: dl/timm_gen/repo/executable/generate/generated_text.txt, one line per line.
6. Languages: dl/bible/{Latin,Italian,German,Finnish,Vietnamese}.xml, verse text, lower case,
   runs of letters, first 30,000 words, cut into lines of 8 words. Glyphs are characters.
7. Cells: across pair = (last glyph of a unit, first glyph of the next); within pair = adjacent
   glyphs in one unit. In each table expected = row total x column total / table total.
   Keep cells with expected >= 20 in both tables. rho = Spearman (average ranks) of the two
   obs/exp lists.

## Tolerances

None of the values below is a shuffle score or a planted or control score, as far as the report
and rows show. So each must match to its last printed digit: counts exactly, rho after rounding
to 2 decimals. The chant sample is a seeded draw: it is judged under the reviewed code's seed and
order. If the code shows that a deciding value is itself averaged over draws, its tolerance is
4 sqrt(SE_target^2 + SE_own^2) plus half the last printed digit, with the code's draw count.
A value that depends on set order is run under PYTHONHASHSEED 0 to 4 and judged by the spread.
If the logged values need the loader as it ran when logged, they are judged under it and the
committed loader's values are shown beside them.

## Deciding rows

- Chant sample size: 1659 chants.
- Units for all 11 texts.
- Stream rho for all 11 texts, so chant +0.94 / +0.89 / +0.86, Voynich A +0.46, B +0.62, Timm
  +0.12 and the five languages (-0.18 to +0.09).
- Gate: chant sung-word rho >= +0.30 (shares the trait); <= +0.10 would mean it does not.
- Call: F094 "supported".

Other columns of the shared table belong to T095, T096 and T098 to T100 and are not recounted.

## Decision

supported if every deciding value matches and the gate and call follow; refuted if one fails,
with the failing case; undecided if a check cannot run.
