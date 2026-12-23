# T1280 · Independent recount of T763's rare-glyph loader shift audit

Hypothesis, rule and runner are in the task. This plan is written before any count.
Inputs read from results/t763/: plan.md, README.md, counts.csv and F876 only. T763's
scripts and logs stay unopened until my counts are written. Python 3, standard library,
one process, no solver (`solver` is not called; `git log -1 --format=%h -- solver` is
irrelevant here and recorded as not used).

## What is rebuilt

Two readers of the same ZL3b-n / IT2a-n paragraph lines (`P` loci, language from the page
header `$L=`), differing only in which words are accepted:

| Reader | Accepts a word when |
|---|---|
| original (T328 loader) | whole word matches `[a-z]+` after markup removal |
| alternative (T621 rule) | whole word matches `(?:[a-z]\|@ddd;)+`; `?`, apostrophes and malformed codes still reject |

Each accepted word keeps its physical index among the line's dot/comma-separated tokens, so
repeated spellings stay distinct. A unit is shifted if its word's physical token differs
between readers, or the unit exists in only one reader (added or lost). Denominator is the
union of units over both readers.

Units: line first word; line last word; word after a `<->` gap (key = marker offset in the
line); gap pair (left, right word); paragraph head (explicit `<%>` only; and T328's
`<%>`-or-`@`-locator); page opener (first accepted word of a page); adjacent-line pairs;
and the per-finding frames listed under Deciding rows.

## Tolerances

Every value is an exact count or a count ratio. No value comes from draws, so there is
no Monte Carlo standard error and the tolerance is zero: a ratio matches only if both the
shifted count and the unit count are equal. A flag is "over the bar" if shifted/units > 0.02
before rounding.

## Deciding rows

1. README table, ZL3b: page opener 15/196; A head 16/234; B head 7/475; pooled explicit
   head 23/709; T328 head 23/712; line opener 29/4023; line end 24/4023; word after gap 2/733.
2. IT2a: zero shifted units in every row of 1, with the denominators reported.
3. The nine named findings, one input cell each, and their over-2% status:
   F084 7/234, F124 29/1443, F159 15/210, F203 16/190, F296 18/225, F371 11/114,
   F373 12/179, F380 10/87, F415 11/127.
4. Direct T328 importers: 114 scripts that import the loader module.
5. The set of findings flagged above 2% on a direct input unit equals the nine.

Not deciding, reported as comparison: other counts.csv rows that reduce to units rebuilt for
1-3 (first, last, break, after, pair, adjacent-last, heads in A/B), the B/secondary flags,
the "nine more" findings (a tally of counts.csv flags; no independent frame for most) and
F876's claim that line openers, line ends and post-gap words stay below the bar.

## Verdicts

supported if every deciding value matches; refuted if one fails (with file:line of the
failing case in checks.csv); undecided if a deciding check cannot run. A frame whose
definition cannot be rebuilt from the plan and the finding's own script is listed as an
unstated step; if it prevents a deciding cell it makes that row undecided, not failed.

## Unstated steps (taken from the reviewed loader's convention)

Glyph units (cth ckh cph cfh ch sh) do not matter for position shifts; shifts compare
physical word tokens, not glyphs. Other parse steps follow T328's `lines()`: `[a:b]`
keeps the first reading; `<...>` removed; `{x}` keeps x; `,` and `.` both split words;
`<->` marks a gap; a gap flag counts only if an earlier word is accepted on the line;
fRos and other page ids not matching `f\d+[rv]\d?` are skipped; lines on pages without
`$L=A|B` are skipped (page-turn frame may differ). Each is listed in README.md.

Controls: a synthetic miniature with a rare word at each position, a gap and a repeated
spelling must give the hand-computed shifts; a broken reader (rare words rejected in both)
must give zero. Controls run before the manuscript counts.

Run on a sprite (Linux), not the named laptop; recorded as a deviation.

## Amendments after the counts (labeled post-run, not part of the rule above)

- Importer cutoff: the plan did not say which tree T763 froze. The checkout has one commit, so 5621a759 is not
  available. Counted first with task id <= 760 (114), then with the rule "tasks whose findings are all <= F852",
  taken from README's "852 findings examined" (114). Both are listed in checks.csv logic and README.
- F296: the first pass counted the footer label pool as part of the footer unit (23/225). The README says the
  unit compares two three-word windows and calls labels an unordered pool, so windows only (18/225) is the
  reading judged. Both are in frame_counts.csv.
- F159: the length set for eligible titles first included each paragraph's first word; the reviewed frame excludes
  it. Fixed after one IT2a denominator differed (226 against 227). No shifted count changed.
- Deviation: ran on a Fly sprite (Linux, Python 3), not on surface-laptop-4. Solver not used.
