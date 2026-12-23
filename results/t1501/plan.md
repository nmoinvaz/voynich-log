# T1501 plan: recount of T078 and T081 (issue #1104)

A counting recount: does a page's first line hold more page-unique words than its later lines.
Nothing is read or decoded. Written before any count.

## Read before the blind pass

- results/t078.md, results/t081.md, the T078 and T081 rows, F078 and F079, the issue.
- The docstrings (only) of scripts/t078_first_line.py and scripts/t081_first_line_macer.py.
  They give the arguments REPO BIBLES WORK DL and do not say where either text comes from.
- To find the Macer text: README.md and extract.py in voynich-research,
  research/2026-11-18-noms-dans-les-notices/historique/, and the headings of source.wiki.gz there.
  Neither is a reviewed script.
- The first lines of dl/dioscorides/dioscorides.xml and its tag names.
- Not read: results/t1445/, results/t1402/.

## Inputs

- dl/ivtff/ZL3b-n.txt
- dl/dioscorides/dioscorides.xml
- ~/Source/voynich-research/research/2026-11-18-noms-dans-les-notices/historique/source.wiki.gz

## Parse steps (blind pass)

- Page-unique: a token is unique when its word type occurs on no other page of the same text set.
  Share = unique tokens / tokens, pooled over pages. Ratio = first share / later share.
  Only pages with 2 or more lines count, both as pages and for uniqueness.
- Voynich: paragraph loci only (locus type P). Inline <...> comments removed, <-> splits words,
  [a:b] takes a, braces removed and their letters kept, words split on . and ,.
  Words holding ? are dropped. A first line is the first paragraph locus of the page.
  Herbal: folio number 1 to 57. Non-herbal: 58 and up. All: both, uniqueness over all pages.
- Dioscorides: each div subtype="chapter" is a page. <note> and <head> removed, other tags removed.
  Words are runs of letters, lowercased, NFC. Cut into lines of 10 words.
- Macer: each ==numeral. title.== notice is a page, each verse line a line.
  {{Versus|n}} and <poem> tags removed. Words as in extract.py (lowercase, marks stripped).

## Tolerance

No value is draw-based. Counts match exactly. Shares match at 0.1 percentage point and ratios
at 0.01, each after rounding the recount to the printed digits. Outcomes and calls match exactly.

## Deciding rows

Every number in F078, F079 and the two report tables: page and chapter counts, first and later
shares, ratios. Also the calls: Dioscorides ratio below 2 (control fails), Macer ratio below 2
(control fails), herbal ratio minus f58+ ratio below 0.5 (not herbal-specific).

## Decision rule

Supported if every deciding value matches and the control outcomes and calls follow. Refuted if
one fails, with a concrete case. Undecided if a check cannot run. Unstated steps are judged under
the reviewed code's convention, read after the blind counts are pushed; if the logged values need
the loader as it ran when logged, that loader decides and the committed loader's values are shown.
