# T1719 · Independent recount of T643 (q above ch inside a paragraph)

Reviewer: not the author of T643 or T639. Python standard library only.
Script: `scripts/t1719_recount.py`. Data: `DL/ivtff/ZL3b-n.txt`, `DL/ivtff/IT2a-n.txt`.
Written before any F, R, expectation or p was computed.

## Disclosure of work done before this plan

Only two loader checks ran before this plan: counts of text lines and paragraph
starts, tried under several start rules, to find the rule that gives the stated
line and paragraph counts (ZL A 234 / B 478 paragraphs; IT2a A 253 / B 493;
lines A 1557 / B 2466 in both). No opening class, F, R, expectation or tail
was computed. Those four paragraph rows and the line rows are therefore
**calibration**, not independent checks. They are listed as such and do not
count toward "supported" on their own.

## Hypothesis and rule

T643's stated values follow from its stated rule when recomputed from the
reports and task rows alone. Sources read: `results/t643/*`, `results/t639/*`,
the T643 and T639 rows of `tasks.csv`. No t643 or t639 script is opened,
imported or run before `blind.csv` is saved.

## Rebuild (stage 1, blind)

* Loader: ZL3b-n and IT2a-n. Text lines are loci of type `P` (any subtype).
  Section A or B is `$L` of the page header (same pages for both readings).
  Lines are limited to loci present in both files (drops fRos and f106r.29 in ZL).
* Paragraph: starts at a line with `<%>` or locus marker `@`; lines are in file order.
* Opening: first word of the line after markup cleaning. Class q if it
  starts with `q`, class ch if it starts with the two letters `ch`, else other.
  (`cth ckh cph cfh sh` are other.)
* Fixed lines: first, second and last line of each paragraph. Middle lines
  are the rest. A paragraph is movable if it has at least two middle lines.
  Variable: F or R is not constant over its arrangements.
* F = adjacent pairs (q above ch) over all adjacent pairs in the paragraph,
  R = ch above q, D = F - R. A and B pooled.
* Null: each paragraph's middle lines permuted uniformly and independently.
  Exact joint law of (F, R) by dynamic programming over distinct arrangements,
  big-integer counts, convolved over paragraphs. Expectations are exact.
  p = inclusive upper tail P(F >= F_obs), P(D >= D_obs).

## Unstated steps (blind choice; reviewed code's choice added after stage 2)

| Step | Blind choice |
|---|---|
| Which lines count | type `P` loci in A/B pages, common to ZL and IT2a |
| Paragraph start | `<%>` or `@` marker |
| Tags `<...>` | removed |
| `{...}` | deleted with its letters (loader as it ran when T643 was logged) |
| `[a:b]` | first alternative |
| `@NNN;` extended glyph | one unknown glyph, class other |
| `?` | unknown glyph, class other |
| Apostrophe | removed |
| Word separators | `.` `,` and `-` |
| Glyph units | only `ch` at the start is class ch; `cth ckh cph cfh sh` are not |
| Section for IT2a | the page's `$L` in IT2a (same as ZL) |

## Controls (reported before the manuscript is scored)

1. Machinery: DP distribution against brute-force enumeration of all distinct
   arrangements on toy pages with fixed first, second and last lines; exact match required.
2. Own re-run of T643's three control kinds on texts drawn from the
   manuscript's own paragraph inventory, Random(1719), 20 trials per
   reading per kind (and 400 trials as a second, supplementary table):
   * unplanted: shuffle middles; call ordered if p(F) < .01 and p(D) < .01.
   * ordered plant: middles drawn uniformly conditional on F = target,
     target = min(maximum attainable F, round-half-up(2 E[F])).
   * neighbor plant: middles drawn uniformly conditional on F + R equal to
     the total F + R of that trial's ordered plant.
3. Gates (own counts): ordered >= 18/20; neighbors <= 1/20; unplanted <= 1/20;
   per reading. Exact power: P(called ordered | F = target), by exact summation.
   A failed control is reported first and stops manuscript scoring.

## Tolerances

| Value | Rule |
|---|---|
| Line, paragraph, movable-paragraph, movable-line, variable-paragraph counts; F, R, D by section and pooled | exact |
| Expected F (pooled), expected R | exact; match to the 3 printed decimals (|diff| <= 0.0005) |
| Exact tails p(F), p(D) | exact; match to the printed digits, |diff| <= half of the last printed digit (README rounds to 3 digits, tables.md to 8) |
| Goal, maximum, target | exact |
| Exact power | exact to the printed 4 decimals |
| Control counts out of 20 (ordered, neighbors, unplanted) | draw-based. n_t = 20 (T643 plan: 20 trials), n_own = 20 (judged) with pooled pbar = (h_t + h_o + 1)/(n_t + n_o + 2). Tolerance in counts = 4 * n * sqrt(pbar (1 - pbar) (1/n_t + 1/n_o)) + 0.5 where n = 20 and half a printed digit = 0.5. The draw count is rechecked against the code after stage 2. |
| Gate outcome | pass / fail per reading must equal the target's |
| Call | "Ordered" must follow from the recount |

Decided by: every row above except the four paragraph rows and the line rows
(calibration), which are reported but not deciding. D tail and F tail are
deciding. A and B descriptive counts (32/13, 31/10, 31/13, 31/10) are deciding
because they are exact counts.

## Verdicts

* supported: every deciding value matches and gates and the call follow.
* refuted: one deciding value fails, with a concrete case (reading, section, paragraph).
* undecided: a check cannot run (e.g. a control fails in my own run, or the
  loader cannot reproduce the stated mobility rows under any stated convention).

## Abstain conditions

* Own controls fail the gates in a reading: report that reading's controls, do not score it.
* Mobility counts (353 / 1812 / 66 and 352 / 1772 / 63) not reproduced under
  the blind choices: report the mismatch before scoring and then try reviewed
  code's conventions in stage 2 (listed in README as unstated-steps table).

## Determinism

Fixed seeds, no set or dict iteration order dependence. Run twice and under
PYTHONHASHSEED 0 to 4; outputs must be byte-identical.
Nothing is committed or pushed by this runner; the coordinator commits.
