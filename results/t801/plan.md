# T801 plan: do the paragraph-flagged producers read IT2a's own paragraph marks?

Code audit. No score, gate or solver is run, `findings.csv` is not edited.

**Question.** For T625, T658, T705, T707, T760, T767, T774 and T775, does the IT2a arm take paragraph
starts, ends and heads from IT2a's file, or from ZL's?

**What would favor "own marks".** Every IT2a arm opens `IT2a-n.txt` and builds its paragraphs from
that file's `<%>`, `<$>` and `@` marks, with no ZL-derived unit list or boundary reaching it.

**What would refute it.** An IT2a arm that takes unit lists, paragraph indexes or boundaries from a
ZL3b call (the reference chain would then show a ZL file or a frozen ZL list in the IT2a path).

**Method.**
1. Read each producer's IT2a call down to the file open. A docstring is not evidence.
2. Call the producer's own loader on `IT2a-n.txt` (loaders only, no gate or score), log every file the
   loader opens, and align its lines to loci by replaying its acceptance rule with an assertion on
   length, page and start flag.
3. Compare the line roles the producer's paragraph builder gives with T794's IT2a roles
   (`results/t794/lines.csv`, mode explicit for T760, T767, T774, T775; start-only for T625, T658, T705,
   T707). Count lines whose role differs and label each cause.
4. If an arm took ZL's boundaries, count the IT2a units T794 shows would change.

**Decision rule (fixed now).**
* Own marks: the file opened is `IT2a-n.txt` and the loader's start flags equal IT2a's own marks on
  every line it reads.
* A role difference against T794 is a reader difference, not a mark difference, when every differing
  line sits in a paragraph holding a line the reader skips. Anything else is reported as unexplained.
* Verdict per finding: "own marks" or "ZL boundaries". Mixed or unexplained cases are named.

Everything beyond this (extra counts, the pair-set note on T658) is exploratory and labeled so.
