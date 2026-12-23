# T1499 plan: recount of T111 (coupling kept across punctuation)

Issue #1102. Written before any count. Solver commit: 73d38a1c (no script here calls the solver,
so it was not built).

## Read before the counts

The T111 section of results/t109_112.md, the T106 and T111 rows of tasks.csv, F102 and F108 of
findings.csv, the issue, and the raw data files in dl/. Not opened: scripts/t109_112.py, mx.py,
repeat_screen.py, t106_verse.py, their imports, T111 logs, results/t106.md, results/t1445/ and
results/t1402/. The runner had read vx.py and the T125/T126 code in earlier tasks; they are not
opened for this recount before the counts are pushed. No T111 code is remembered.

## What is counted

1. Word count of Apicius, Herodotus, Dioscorides and Dante.
2. Per text, the number of adjacent word pairs across a sentence mark, across a comma and with no
   mark.
3. Per text, coupling kept across sentence marks and across commas.
4. Coupling kept across line breaks in Currier A and B.
5. The T111 call: sense-break reset if kept <= 50% across sentence marks in 2 of the 3 prose texts
   (Apicius, Herodotus, Dioscorides); no reset if >= 80% in 2 of 3.

The chant barline row (61 to 71%) is taken as printed.

## Parse steps (first pass; the report leaves them unstated)

Common: text is NFD-normalized, combining marks removed, lowercased, final sigma read as sigma.
A word is a maximal run of letters. Every other character separates words, apostrophes included.
Digits are not words. Sentence marks: . ; : ? ! and the raised dot (U+00B7, U+0387; the Greek
question mark U+037E folds to ; under NFD). Comma: ",". A pair counts as "sentence" if any sentence
mark lies between the two words, else "comma" if a comma does, else "no mark". Other punctuation is
ignored. The stream runs on across markup, paragraphs and files.

- Apicius: dl/apicius/apicius1..5.shtml, decoded as UTF-8, else cp1252. The <body>, without the
  pagehead paragraph and the closing navigation table. Tags removed, entities unescaped, soft
  hyphens deleted. Titles in <b> and editor's brackets [ ] are kept as text.
- Herodotus and Dioscorides: the <body> of the TEI file. <note> elements (footnotes, apparatus) and
  <head> elements dropped. In <choice>, <sic> dropped and <corr> kept. All other tags removed with
  their text kept (<del> and <add> included). A tag splits no word unless white space is there.
- Dante: dl/verse/dante.txt between the Gutenberg START and END lines. Verse lines are the non-empty
  lines from each "• Canto" heading, taking only lines indented by exactly two spaces that are not
  headings or rules; the reading stops at the special-character table. Only pairs inside one verse
  line count, for all three classes. The word count is all words of those verse lines.
- Voynich: dl/ivtff/ZL3b-n.txt, paragraph loci (type P), Currier language from the page header.
  Inline <...> comments removed (<-> splits words), [a:b] takes the first reading, braces removed
  and letters kept, "." and "," split words. Words with "?" or a non-letter are unreadable: no pair
  includes them. ch, sh, cth, ckh, cph, cfh are one glyph each. Line pairs: last word of a line and
  first word of the next line of the same page and paragraph. No-mark pairs: adjacent words within a
  line.

## Statistic

For a list of pairs, coupling = MI(last symbol of the left word; first symbol of the right word), in
bits, minus the mean MI over R = 20 permutations of the right symbols.

kept = coupling(class pairs) / mean over D = 200 draws of coupling(sample of no-mark pairs of the
same size, without replacement). Seeds are fixed strings per text and class. No result depends on
set or dict order.

## Tolerances and deciding rows

- Deciding, exact (no draws): the 4 word counts and the 8 pair counts.
- Deciding, draw-based: the 8 kept values of the report table and the 2 Voynich values (-9%, 6%).
  Tolerance: 4 * sqrt(SE_target^2 + SE_own^2) + 0.5 percentage point.
  SE(kept) = sqrt((SE_N/M)^2 + (N*SE_M/M^2)^2), where N is the class coupling, M the mean sample
  coupling, SE_N = sd(permutation MI)/sqrt(R), SE_M = sd(sample coupling)/sqrt(D). SE_target uses
  the same spreads with the D and R the T111 code ran, once it is read.
- Deciding: the call in item 5 and the F108 wording that follows from the rows ("Greek keeps 15-19%").
- No p or share is involved unless the T111 code adds one.
- Not deciding: chant barlines.

Where the T111 code took a step this plan leaves open, the numbers are judged under its convention,
and the step goes to unstated.csv with its effect. The first pass stays committed. If the code's
loader differs from the one that ran when T111 was logged, judge under the logged-era loader and
report the committed one beside it.

## Decision

Supported: every deciding value matches and the call follows. Refuted: one deciding value fails,
with a concrete case. Undecided: a check cannot run.

## Run

python3.14 -I -B, standard library, one process, nice -n 10. Two runs, compared with cmp.
