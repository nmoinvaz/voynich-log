# T1581 · Plan for the recount of T929

Written before any count. Read so far: issue #1184, the T929, T652 and T641 reports
(README, plan, sources, candidate and result tables), the three tasks.csv rows and F1018.
No t929, t652 or t641 script or other T929 output has been opened.

## What is counted

For each of T652's 21 admitted witnesses (F1 B2 B3 V06 VA VC D1 D2 D3 D4 P1 H1 H2 H3 H4
H5 H7 H9 H11 H12 H13): alphabetic physical later lines before split filtering; the retained
token (first, second, empty) under the pooled and under the witness's own interior
vocabulary; the exclusion reason (marked, joined, rare, none) under each. From these: moves,
the four move types, same-slot reason changes, move reasons, decision totals, retained
totals, per-witness shares, the witnesses above 5% (moves * 20 > lines), and any witness
whose retained total crosses 1,000 between the two vocabularies. No opening statistic.

## Parse

- Files: the lists and SHA-256 values in results/t641/SHA256SUMS and results/t652/SHA256SUMS.
- F1, F2, B1, B2, B3, L1-L7 (ALTO): TextLines in blocks tagged MainZone (also numbered) or
  unlabeled; lines tagged default, main or untagged. Block = TextBlock of one file.
- V (PAGE): TextRegions other than marginalia. Block = region. Explicit mark: the preceding
  line ends in a not sign. No vocabulary rule.
- D (TEI): line elements in each surface; words are w elements; abbr branch kept; expan,
  note and del dropped. Block = surface. Explicit mark: a prev link on the first word
  (first lines too) or a hyphen metamark on the preceding line. No vocabulary rule.
- H (xlsx): manuscript_data_metadata.xlsx rows with the listed content names, language
  middledutch, region paragraph or empty. Block = row; lines = text split at newlines.
- P (PAGE): LL123 files, main regions with at least ten alphabetic lines, dummy blocks out.
- Words: fold case, decompose, drop combining marks, split into alphabetic words. Lines
  without a word are dropped.
- First line: the first line of a block or a line with an initial pilcrow. The others are
  later lines.

## Clean step

The line's first word is excluded, by the first rule that applies: (1) the preceding line
ends in a hyphen or equals sign, or another explicit mark above; (2) the preceding line's
last word plus this word occurs in the vocabulary, and more often than this word alone;
(3) this word is absent from the vocabulary and the preceding line does not end in
punctuation. The next word is then the retained token without further tests; none left
means empty. Vienna and Berlin use rule 1 only.

Vocabulary: counts of interior words. Pooled: T641's twelve by language (Latin L1-L7 and B3,
French F1 F2 B1 B2), Herne over all 13 screened H witnesses, Paris alone. Own: the same
count over the witness's own lines only (B3 is both Lisbon volumes).

## Choices the reports leave open

Defaults: a word break at every non-alphabetic character; interior = all words but the first
and last of a line; vocabulary from all alphabetic lines, first lines included; predecessor
within the block; terminal punctuation = last character in a Unicode punctuation class.

The T652 candidate table gives First, Later, Marked, Guessed and Empty for every witness.
These are gates on the pooled pass. Where a default misses them, I try the other natural
readings of the items above and of the parse, and keep the one that matches the table. No
choice is made by looking at any own-vocabulary count. Every such choice goes into
unstated.csv. A gate that no reading meets is reported.

## Tolerances, deciding rows, verdict

All values are counts or shares of counts with no random draws: they match exactly, and
shares match at the printed precision. The issue states no other tolerance. Deciding rows:
every number in F1018 and in results/t929/README.md about the census, the gate totals
(21 witnesses, 84,556 later lines) and the list of witnesses above 5%. Commit hashes and
replay or mutation claims are not census values and do not decide.

Verdict: supported if every deciding row matches; refuted if any fails, with the failing
case; undecided if a check cannot run (an input missing, or the pooled gate not met so the
contrast cannot be trusted). If the reviewed code, read after the blind pass is pushed,
uses another convention for an unstated step, the verdict is judged under its convention
and the blind values stay reported.
