# T1540 · Plan, fixed before any count

Recount of T663 (F744) for #1143. Python standard library only. One process at nice 10.

## Read before this plan

- results/t663, results/t652, results/t641: reports, plans and tables.
- Task rows T663, T652, T641, T1540, and finding F744.
- Named as inputs by T663's plan, and outside the issue's list: results/t442 (sources, the
  GC table t442b_tables.json, the head of t442b_map.md), the T659 plan and tables, the T632
  plan, and task rows T418, T442, T632, T659, T667, T796 with finding F451.
- The one-line docstring at the top of each t663, t652 and t641 script. They state no rule.
- Raw input files, for their formats. Tag and character tallies of several of them were
  printed, including the two line types that make up F1's main zone.

No t663, t652 or t641 script, or anything they import, has been run or read past that line.

## What is counted

The 21 manuscripts T652 admitted, and Voynich A and B in ZL3b, IT2a and GC2a. The other T641
and Herne witnesses are read only for the reference vocabularies. Observed D is never
computed: every text's line lengths are sorted before any shuffle.

## Parse

- Manuscript files: those listed in the T641 and T652 SHA256SUMS, checked by hash.
- ALTO: TextLines of TextBlocks labelled MainZone (any column) or unlabelled; line type
  DefaultLine or unlabelled. A page is a file, a block is a TextBlock.
- Vienna PAGE XML: TextRegions not labelled marginalia. e-NDP: LL123 regions with at least
  10 alphabetic lines. Berlin TEI: line elements per surface; abbr kept, expan, note and
  del dropped. Herne: paragraph or unlabelled regions, Middle Dutch, the named contents,
  ordered by Transkribus page and reading order, text split at newlines.
- Tokens: split at white space and Unicode punctuation, NFD, drop combining marks, casefold,
  keep alphabetic characters.
- A block's first line, and a line starting with a pilcrow, start a unit.
- Predecessor: the previous line with a token in the same block.
- Split filter on later lines: predecessor ends in - = or a not sign; else joined form
  occurs among interior words and the opener is less frequent; else opener absent from
  interior words and predecessor lacks end punctuation (. ! ? ; : and the raised points).
  Vienna uses the marks only. Berlin uses the word links (first lines too) or a hyphen
  marker. Vocabularies: Latin T641 (L1-L7, B3), French T641 (F1, F2, B1, B2), Herne, P1.
- Voynich: paragraph loci, units split at <%>, <$> and page changes. Words split at . , and
  drawing gaps. First alternative, braces and ligature letters kept. A readable word is all
  EVA letters (GC: every unit mapped by the T442 table). Glyphs: ch, sh, cth, ckh, cph,
  cfh count one. Vocabulary: interior readable words of that section and reading.
- Exclusions in order: no readable last word; outgoing split; next opener unreadable; fewer
  than four words after dropping a continued first fragment; last line of its unit.

## Statistic and controls

SD: population SD of the lengths of all retained words on eligible lines. D: (last length
minus mean of the others) / SD. Null SD of mean D: sqrt(sum over lines of (n/(n-1))^2 *
popvar(lengths) / SD^2) / lines. Shuffles: 20 per text, Random(663). Plants in the six
Voynich texts and B3, D3, H1: on the same shuffled bases, Random(1663), 30% of lines rounded,
among lines whose last word can drop by max(1, round(SD)) with a donor of that length. A
pass is a drop of at least .2 with the planted 95% page interval (2,000 draws, Random(663)
per interval, interpolated) below the base mean.

## Tolerances

- Exact: exclusion counts (27 texts, 7 columns), Pages, Lines, Word-SD and Null-SD (to the
  printed digits), Units, Feasible, and the F744 SDs to their printed digits.
- Shuffle pass count k of 20: 4*sqrt(SE_target^2 + SE_own^2) + 0.5, SE = sqrt(20 p(1-p)),
  p = k/20. If k is 0 or 20 in either run, p = (k_target + k_own + 1)/42 for both.
- Plant pass count: the same formula.
- Shuffle minimum and maximum: the SD of the extreme of 20 normal draws is .525 sigma, so
  4*sqrt(2)*.525*NullSD + half the last digit.
- Min-drop and Min-clearance: 4*sqrt(2)*.525*s + half the last digit, s the SD of my 20
  trial values in that text. The README's smallest decrease, the same with its text's s.

## Deciding rows and verdict

Deciding: every row of the three tables in tables.md for all 27 texts, the README's SD and
pass table, "20 of 27" SDs above .02, "smallest mean decrease 0.28428", the F744 SDs, the
plant total, and the gates. A text's shuffle gate follows if its pass count is within
tolerance; the number of texts passing is then not required to equal 1, since a count at the
bar is decided by one draw. The plant gate follows the same way. The call (control-failed,
not scored) follows if at least one text fails the shuffle gate in my run.

supported: every deciding row matches, and gates and call follow. refuted: a deciding row
fails, reported with the case. undecided: a check cannot run.
