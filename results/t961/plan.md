# T961 · Does an independent recount reproduce T954's disputed word cuts?

[Issue 564](https://github.com/nmoinvaz/voynich-log/issues/564), branch runs/i564-t961 from origin/main (47548853).
Runner surface-laptop-4, Python 3.10 standard library, one process at below-normal priority.
Frozen before any count. Inputs read: the issue body, the rule on #557, results/t954/plan.md and README.md, and
results/t442/t442b_tables.json as data (the GC key). Two data files were looked at only to see how GC and RF
lines are written. T954's and T442's scripts and T954's tables are not opened until the recount is written and
run.

## Rule (issue body)

Rebuild the shared plain lines of ZL3b-n, GC2a-n and RF1b-er (GC units rendered through T442b's frozen pooled
GC table), the interior letter offsets where exactly one of ZL and GC cuts, and RF's mark at each; compare
sites, joins, commas and dots by source and by source mark, the losses by eligibility step and the f89v2.22
exception. supported if every count reproduces exactly; refuted if one fails under that reading, with a
concrete case; undecided if a check cannot run.

Decisive numbers (T954 README):

| Source with the cut | Mark | Sites | RF joined | RF comma | RF dot |
|---|---|---:|---:|---:|---:|
| ZL | All | 131 | 118 | 13 | 0 |
| ZL | Definite | 12 | 0 | 12 | 0 |
| ZL | Doubtful | 119 | 118 | 1 | 0 |
| GC | All | 830 | 635 | 195 | 0 |
| GC | Definite | 195 | 0 | 195 | 0 |
| GC | Doubtful | 635 | 635 | 0 | 0 |

| Step | Excluded | Remaining |
|---|---:|---:|
| Shared numeric P keys | 0 | 4,119 |
| Drawing gap in any reading | 616 | 3,503 |
| Empty or nonalphabetic after rendering | 572 | 2,931 |
| Different case-folded letter streams | 1,137 | 1,794 |

Also decisive: 680 eligible lines hold a disputed site; 961 site decisions; 207 definite cuts all kept as
commas; 753 of 754 doubtful cuts joined; the sole exception is ZL's comma on f89v2.22 after letter 52; no cut
became a dot; join shares 90.08% and 76.51%; no disputed offset fell inside a GC unit; the verdict is
supported (both All rows at least two thirds, both at least 50 sites, compared with exact integers).
Beside, not decisive: the published ZL to RF baseline (4,119 common keys, equal token counts .732, 24,507
compared tokens, word identity .933).

## Method

1. Files ZL3b-n.txt, GC2a-n.txt, RF1b-er.txt under dl/ivtff. A P locus is a locus line of type P with no
   letter suffix, in a numeric folio (`f`, digits, r or v, optional digit). Key = (page, integer line).
   A duplicated key in a file is counted and, if any, stops the run (rejected before matching).
2. Cleaned text: strip whitespace; remove `<!...>` comments; remove every other `<...>` tag except `<->` and
   `<~>`; first alternative of each `[a:b]`; drop braces, keep their contents. The letters `.` and `,` and the
   tags `<->` and `<~>` separate. Empty tokens are dropped.
3. Eligibility, each line counted once in this order: (1) key missing in any of the three files; (2) a `<->`
   or `<~>` anywhere in the cleaned text of any of the three records; (3) no tokens, or any token not fully
   `[a-zA-Z]+` after rendering GC; (4) the lowercased concatenations of tokens differ among the three.
4. GC rendering: a unit is `@digits;` or a single other character. Each unit maps through the GC table of
   t442b_tables.json; a unit absent from the table, or mapped to `?`, renders as `?`. ZL and RF use their own
   letters.
5. Cuts: for each source, the set of interior letter offsets (not 0, not the total) where a token ends,
   with the mark of the separator there, `.` definite and `,` doubtful (a dot wins where both occur). For GC the
   offsets count rendered letters. Only offsets on a GC unit boundary are compared; a ZL cut inside a
   multi-letter GC unit is counted separately and dropped.
6. A site is an offset on a GC unit boundary where exactly one of ZL and GC has a cut. Its source is that
   file and its source mark that file's mark. RF's mark at the offset: joined if RF has no cut there, else
   its mark. Count by source and source mark: sites, joined, comma, dot, join share.
7. Second count: attach the separator that follows each letter to that letter and take positions from
   per-letter arrays and the unit-boundary flag of each GC letter.
8. Verdict: untestable if either source has fewer than 50 sites; supported if 3·joined ≥ 2·sites for both All
   rows; refuted if for neither; undecided if for one. Integers only.
9. Fixtures (own toy lines): following ZL alone, joining all, doubtful and definite cuts, both drawing
   breaks, high codes, missing and duplicate keys, a cut inside a multi-letter GC unit, and the thresholds at
   49/50 sites and two thirds exactly. Inverting RF's decision on the all-join fixture must change the result.
10. Baseline (beside): over common ZL and RF keys, equal token counts share, tokens compared on those lines,
    and the share of identical tokens, with tokens split as in item 2 and drawing gaps allowed.
11. Two runs byte-identical.

## Unstated steps taken (each swept one at a time into unstated.csv)

| Step | Default |
|---|---|
| Numeric folio | `f` digits [rv] optional digit |
| Line kind | type P, no suffix |
| Cleaning order | comments, other tags, alternatives, braces |
| Tag removal | all tags but `<->` and `<~>` |
| Empty tokens | dropped |
| Mark where separators repeat | dot wins |
| GC unit | `@digits;` or one character |
| Unit absent from table | `?` |
| Plain test | `[a-zA-Z]+` on each token |
| Letter stream | lowercase of joined tokens |
| Cut at line edge | not interior, ignored |
| Baseline identity | exact token equality |

A convention found only by fitting to T954's numbers is labeled fitted, not independent.

## Outputs

scripts/t961_recount.py, scripts/t961_unstated.sh, results/t961/{plan.md, sites.csv, summary.csv, coverage.csv,
checks.csv, unstated.csv, README.md}.
