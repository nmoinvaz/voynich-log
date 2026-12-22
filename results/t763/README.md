# T763 · Rare words at line and paragraph edges

[Issue 366](https://github.com/nmoinvaz/voynich-log/issues/366) · [Plan](plan.md)

Page openers shift much more often than line openers overall. The count compares
physical word positions. It does not say whether a replacement word
changes a feature, a statistic or a conclusion.

| ZL3b input | Shifted | Units | Share |
|---|---:|---:|---:|
| Page opener | 15 | 196 | 7.65% |
| Explicit paragraph head, A | 16 | 234 | 6.84% |
| Explicit paragraph head, B | 7 | 475 | 1.47% |
| Explicit paragraph head, pooled | 23 | 709 | 3.24% |
| T328 paragraph head, pooled | 23 | 712 | 3.23% |
| Line opener | 29 | 4,023 | 0.72% |
| Line end | 24 | 4,023 | 0.60% |
| Word after drawing gap | 2 | 733 | 0.27% |

The first pass counted three more B heads than T760.
T760 takes explicit `<%>` markers. T328 accepts an `@` locator too.
The additional lines are f84r.37, f84v.42 and f84v.46. Their first
words stay in place. At drawing gaps one position moves and one
enters. IT2a has no changes under this numeric-code rule.

## What to check first

[All cells above 2%](flagged.md) include nine findings with affected
input units and nine others with only a secondary or control flag.
Every flagged cell is in ZL. The table below gives one affected input
per finding. A and B are language labels. A flag applies to the stated
stratum, even where the pooled rate is smaller.

| Finding | Input | Shifted / union |
|---|---|---:|
| F084 | A explicit leading marker, braces discarded | 7/234 |
| F124 | A adjacent line starts on eligible pages | 29/1,443 |
| F159 | A title words of eligible length | 15/210 |
| F203 | A second words of paragraph openings | 16/190 |
| F296 | Page transitions, first and last three positions | 18/225 |
| F371 | A page-first words | 11/114 |
| F373 | A herbal paragraph starts | 12/179 |
| F380 | Herbal page starts on multi-paragraph pages | 10/87 |
| F415 | First position of eligible herbal head windows | 11/127 |

F124 clears the strict bar by a fraction of a percentage point.
F296's quire-only subset has no shifted units. F788's cross-break
comparison stays below the bar. The first-to-second comparison on
the same pages clears it. In F795 only the descriptive opening bin
clears it. F322 illustrates why the eligibility check matters.

| ZL A opening triples | Shifted | Union |
|---|---:|---:|
| All within paragraphs | 25 | 1,089 |
| T319 after dropping first lines and filtering near repeats | 5 | 621 |

## Audit files

| Static inventory at 5621a759 | Count |
|---|---:|
| Python scripts inspected | 1,110 |
| Direct T328 importers | 114 |
| Reader definitions or possible paths, including pools | 693 |
| Findings examined | 852 |
| Findings with at least one candidate script | 730 |
| Linked paths absent on disk, both legacy audio | 2 |

The two missing audio files are F132 and F142. Their ledger references
remain visible. An unresolved file cannot verify its producer. F764
reads saved T632 targets. F839 reserves an invalid final slot. The
panel runner's dispatch table supplies script paths for T646 and T734.
Only the script inventory and the underlying data at this snapshot
are in scope.

- [Review queue](flagged.md) separates direct input shifts, screens and
  controls. A screen suggests where to check the study's own subset.
  A control-only or descriptive shift need not touch the verdict.
- [Unit matrix](counts.csv) links each reviewed position to a finding.
  A cell is shifted over total. The scope is a language or the pooled
  sample. The two readings are parallel checks on the same kind of unit.
  A check in IT2a does not imply that the original study used IT2a.
- [Position counts](positions.csv) split changes into moved, added and
  lost positions. The union counts a physical unit once. The fraction
  must exceed 2% before rounding. A unit on a page pair is indexed by
  its upper page. The page-turn study pools both languages.
- [Scripts](scripts.csv) gives the candidate reader functions and the
  outgoing calls and line numbers for each script in the frozen tree.
  An import alone can be unused. A literal match alone can come from
  a label reader, a check on Latin or a reader that keeps unknown slots.
- [Findings](finding_audit.csv) gives each ledger result path, paths
  verified on disk, and candidate producers. Task numbers, task
  script fields and result paths can point to a family of scripts.
  The static scan does not prove which branch of a script ran.
  [Unresolved links](unresolved.csv) need manual review.
  T413d and T418 belong to T762 and are excluded from scoring.

## What the units mean

Keep the existing text, layout and unreadable-token filters. Allow
complete numeric glyphs of the form `@123;` in otherwise plain words.
The original and alternative word lists must equal T328 and T621
respectively. A line key is the folio and locus number. Compare indices
within the original token list so repeated spellings stay distinct.
For a drawing gap the key includes its original marker offset. A pair
moves when either endpoint changes. A window moves if any member does.

The braceless reader removes the contents of braces as T086 and T092
do. Normal parsing retains them. Section heads use the section header
and paragraphs grouped by page and start flag. The T685 hand map uses
ZL for both readings. The page-turn frame keeps adjacent pages in file
order and excludes foldouts. It includes pages without a language tag.
An initial A/B restriction missed one facing pair. Restoring T662's
scope reproduced its facing and turned inventories. T294 uses all
locus types to establish page order and compares its two three-word
windows before the minimum length test. Labels in the footer form
an unordered pool. T086 requires a marker at the start of the text.
Its B count therefore differs from T760's anywhere-in-line test. The position checks compare inventories
with T760, T662, T705 and T707.

A word pool can lose a rare word without assigning another word to its
position. A whole-line clean filter excludes rare tokens before edge
selection. Neither receives a fictitious zero shift rate. The scan
cannot establish a study's final fitted sample or trace every dynamic
call. The broader screens describe loader input only. They cannot rule out
larger changes after other study-specific filters. No study statistic
is recomputed. The original findings stay as
recorded.

## Reproduce

Use the frozen T763 branch with the repository root as working
directory. REPO points to the local research archive. DATA points to
the local dl directory.

```sh
nice -n 10 python3 -I -B scripts/t763_report.py "$REPO" "$DATA/bible" scripts "$DATA"
```

Append one of `gap`, `edge`, `rare`, `trace` or `result` to inject a
fault. Each failed at its intended check before writing output. Two complete
runs gave byte-identical CSV files and review queues.
