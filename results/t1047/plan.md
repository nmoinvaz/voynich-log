# T1047 · Independent recount of T794's paragraph boundary agreement

Written before any count. Inputs read for the rule: results/t794/README.md, results/t794/plan.md,
tasks.csv rows T794 and T397. The "rule on #397" is not in the materials on this machine (T397's row
is about slot topic and has no paragraph rule); the T794 plan is the only rule text used.
The reviewed code and its CSVs are read only after the first recount.

## Hypothesis

T794's published counts follow from its stated rule:

* line-role changes against ZL3b: ZL1b 78, 1c 42, 1r 71, IT2a 139, GC2a 139, FG2a 134, CD2a 212
  (missing role context 0, 0, 0, 15, 0, 213, 2003; ZL2b and 3a 0 and 0)
* lost / gained links, all P loci: 1b 4/25, 1c 2/14, 1r 2/25, IT2a 46/12, GC2a 43/10, FG2a 44/12, CD2a 2/70
* under IT2a, T658 loses 45 of 3,311 within-paragraph links (2 missing) and 62 of 712 paragraphs
  change membership (1 missing); under GC2a 41 and 25 (0 missing)

## Stronger alternative

The counts depend on parse steps the plan leaves open (which lines are P lines, what counts as a
start or end, how a neighborhood is compared, how T658 selects its paragraphs). A recount under a
plain reading would then differ by small amounts, and exact agreement would need the code's choices.
Exact agreement under a plain reading favors the stated rule. Agreement only after adopting the
code's conventions is reported as such, with each convention in the unstated-steps table.

## Plain reading (fixed now)

Standard library only. Files: ZL3b, IT2a, GC2a, FG2a, CD2a from dl/ivtff; ZL1b, 1c, 1r, 2b, 3a
downloaded from voynich.nu (URLs and sha256 in sources.md; sha256 compared with T794's sources.csv).

1. A line is `<page.N,Xyz>` followed by text. A P line has `P` as the second character of the
   locus type. Key = (page header id, line label as written). Page = the page id before the dot.
   Native order = file order within a page. Non-P lines are skipped, not bridges.
2. Explicit start = text begins with `<%>`. Explicit end = text contains `<$>`. Locator start =
   locus type begins with `@`.
3. Reading E (the all-P table): a new paragraph begins at a page change, at an explicit start, and on
   the line after an explicit end. Reading S (T658): a new paragraph begins at a page change, at an
   explicit start or a `@` locus; ends are ignored.
4. Role by precedence: only (length 1), first (index 0), last (index n-1), second (index 1), middle.
5. Role comparison: a line is compared when its key is in both files and its neighborhood (the keys
   of up to two preceding and one following P line on the page) is identical in both. Otherwise it
   counts as missing role context. Lines absent from the other file are counted apart (absent).
   Changed = compared lines whose role differs.
6. Links: consecutive P lines on a page. A pair is comparable when the two keys are consecutive in
   both files. Lost = same paragraph in ZL3b and not in the other file; gained = the reverse.
7. T658 units: reading S paragraphs of ZL3b with at least two lines (one link at least); links =
   consecutive pairs inside them. Membership comparison: all members present and consecutive in the
   other file and the line before the first and after the last (or the page edge) are the same keys
   in both; otherwise missing. Changed = the other file's reading S paragraph holding the first member
   is not exactly the member set. A link is lost when comparable and the two lines sit in different
   paragraphs of the other file; missing when the pair is not consecutive in the other file.
   (If this does not give 712 and 3,311 for ZL3b, the selection step is an unstated step and is
   taken from the reviewed code, then labeled.)

## Decision rule

* supported: all seven role-change counts, IT2a's 45 lost links and 62 changed paragraphs reproduce
  exactly, under the plain reading or under the reading with the code's conventions for the
  unstated steps. The table states which.
* refuted: one of those nine numbers differs under the code-convention reading; the first
  discrepant case is given as file:line.
* undecided: a source cannot be obtained or parsed.

Secondary checks (reported, not in the rule): missing-context counts, lost/gained links per file,
P line, start, end, locator counts, GC2a's T658 numbers, the ZL2b/3a zeros.
Two runs must be byte-identical. Everything chosen after seeing a count is labeled exploratory.
