# T1426 · Predicting ZL word spaces from nearby glyphs

Base `fcdcce1edb09f37ce4fba40ce91855855ffabc22`. Before counting
use only #1029, the two reports and the four ledger rows below.
Push this plan before counting. Commit toy checks before scoring.
Commit the blind counts before inspecting either implementation or
its dependencies. Rebuild the measurements independently. Take all
language, syllabified and Timm comparisons as printed.

## Deciding values

Check each occurrence separately. Include all printed manuscript
F1 scores, comparison statements and calls. No precision, recall or
counts are printed. Supply them as diagnostics with the raw confusion
counts. Neither reconstruction uses the outside texts as input.

| Source | A F1 | B F1 | A comparison | B comparison | Call |
|---|---:|---:|---|---|---|
| results/t067.md:3–4 | .857 | .898 | | | |
| results/t067.md:11–12 | .857 | .898 | above .945 false | above .945 false | |
| findings.csv:69 F068 | .86 | .90 | above four plain rows and Timm, below Vietnamese | same | refuted |
| results/t073.md:3–4 | .857 | .898 | | | |
| results/t073.md:8–9 | .857 | .898 | in [.867,.935] false | in [.867,.935] true | |
| findings.csv:70 F069 | .857 | .898 | below range | inside range | undecided |

Use the task rules in tasks.csv:68,74. Evaluate unrounded F1 against
the fixed external F1 values. Require both readings to clear the bar
for support and neither for refutation. Split outcomes are undecided.
For T067 require strictly above every language. For T073 use the
inclusive range in the report. Record the difference between the
controls named in the task and those tabulated. Do not adjudicate
other findings about word length or repeats.

| Fixed comparisons | F1 |
|---|---:|
| Latin | .734 |
| Italian | .793 |
| German | .814 |
| Finnish | .774 |
| Timm | .802 |
| Vietnamese | .945 |
| Syllabified Latin | .867 |
| Syllabified Italian | .935 |
| Syllabified German | .872 |

## Blind reconstruction

Read DATA/ivtff/ZL3b-n.txt in file order. Use numeric folio and
panel headers with $L=A or B and nonempty P lines. Pick the first
bracketed alternative. Treat a drawing gap as a boundary, remove
tags, keep letters inside braces, split dots and uncertain commas,
and admit only lowercase alphabetic words. Count cth, ckh, cph,
cfh, ch and sh before single glyphs. Keep A and B separate.

The reports do not specify split units, line edges, ties or unseen
contexts. For the first pass take the first floor(half the lines)
as training and the rest as test. Within each line concatenate
glyphs and mark cumulative word lengths as spaces. Exclude line
edges and positions without two glyphs on each side. No padding
or crossing lines. For each ordered four-glyph context tabulate
training spaces and nonspaces. Predict space on a strict space
majority. Predict no space in ties and unseen contexts. Pool test
positions for TP, FP, FN and TN. Report precision TP/(TP+FP),
recall TP/(TP+FN) and F1 2TP/(2TP+FP+FN), using zero for an
empty denominator. Keep counts of unseen and tied contexts.

After committing this pass inspect the original sources, document
unstated conventions and effects, and judge using the reviewed
conventions. Compare both retaining and deleting brace contents.
If only the loader at logging reproduces the targets, judge under
it and report the committed loader alongside it.

## Tolerances and verdict

* Counts, comparisons and calls exact. Deterministic precision,
  recall and F1 must match at the printed digit. Half a unit is
  .0005 for three places and .005 for two. No tolerance from
  sampling test positions.
* For a draw-based value only, add four times
  sqrt(SE_target² + SE_own²) to half the last printed unit. Use
  actual draw counts from the reviewed code. If unreported take
  SE_target = SE_own sqrt(n_own/n_target). Estimate SE_own by
  the sample standard deviation over independent draws divided by
  sqrt(n_own), or sqrt(p(1-p)/n_own) for a binomial share. For a
  p or share at zero, one or 1/(n+1) in either run use
  q = (hits_target + hits_own + 1)/(n_target + n_own + 2)
  and SE = sqrt(q(1-q)/n) for each run.
* Support the recount if every deciding value matches and both
  calls follow. Refute on a deciding mismatch with a concrete case.
  Report undecided if a required check cannot run. Require passing
  toy checks, failing mutations and byte-identical reruns.
