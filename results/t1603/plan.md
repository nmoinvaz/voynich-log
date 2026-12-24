# T1603 plan: blind recount of T103

Written before any count. Sources read: results/t101_104.md, t095_100.md, t071.md, t042.md,
the T042, T071, T097 and T103 rows of tasks.csv, finding F100, issue #1206.

## What is counted

Stream rho: Spearman rho (average ranks) between across-word and within-word obs/exp, over
glyph-pair cells. Also the number of cells.

Texts: Latin words, Latin re-cut at random, Latin syllables, Latin 4-letter blocks, Voynich A,
Voynich B. Secondary (F100 notes column, from T071): R for Voynich A, Voynich B, re-cut Latin.

## Parse steps

Latin
- dl/bible/Latin.xml, text of each `seg` element in document order.
- NFD, combining marks removed, lowercase, ae and oe ligatures expanded, words are runs of a-z.
- First 30,000 words, cut into lines of 8 words (3,750 lines).

Random re-cut
- Per line, join the letters and place the same number of spaces at distinct random positions.
  random.Random(seed), seeds 0 to 39. The reported value is the mean.

Syllables (T042; its report gives only one example line)
- Nuclei are maximal runs of aeiouy. One consonant between nuclei goes to the next syllable.
  Longer clusters split before the last consonant, or before the last two when they are
  stop or f plus l or r, or ch, ph, th, qu. A word with no vowel is one unit.

4-letter blocks
- Per line, join the letters and cut into blocks of 4; the remainder is a short block.

Voynich
- dl/ivtff/ZL3b-n.txt. Pages with $L=A or $L=B. Paragraph loci (type P). One locus is one line.
- Remove <...> tags and comments. [x:y] takes x. Braces removed, letters kept. Words split at
  periods and commas. A word with ? or * is dropped and breaks the pair chain.
- cth, ckh, cph, cfh, ch, sh are single glyphs; @NNN; is one glyph; else one EVA letter.

Stream rho
- Within table: adjacent glyph pairs inside a unit. Across table: last glyph of a unit and first
  glyph of the next unit on the same line.
- Expected count of cell (a,b) in a table is row(a) * column(b) / total of that table.
- Cells kept: expected >= 20 in both tables.

R
- MI (bits) of the across table minus its mean over 100 shuffles of the first glyphs, divided by
  the MI of the within table, on all cells.

## Tolerances (fixed; not widened later)

- Exact rows (words, syllables, blocks, Voynich rho and cell counts): equal at the printed digits
  (rho to 2 decimals, counts as integers).
- Draw-based rows (re-cut rho and cells, R): |mean - target| <= 4*sqrt(SE_t^2 + SE_o^2) + h.
  h is half the last printed digit (0.005 for rho and R, 0.5 for cells). SD is over seeds 0 to 39
  of the single-draw value. SE_o = SD/sqrt(40). SE_t = SD/sqrt(m), where m is the number of draws
  the target code ran (taken as 1 until the code is read).
- No p or share rows exist here.

## Deciding rows and rule

Deciding: rho and cell count of the four Latin texts (T103 table), and Voynich A and B rho (F100).
Not deciding: R values.

Gates: re-cut Latin rho >= +0.40 means rho does not point to melody; all three of re-cut,
syllables and blocks <= +0.15 means it does.

supported: every deciding value matches and the gate outcomes and call follow.
refuted: a deciding value fails, with the concrete case.
undecided: a check cannot run.

Judged under the reviewed code's convention where a step above is unstated in the reports, and
under the loader as logged if it differs from the committed one.
