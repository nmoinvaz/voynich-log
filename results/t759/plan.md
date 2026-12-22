# T759 plan: do line-final words pair with the line-final word above?

Issue #362. Written and committed with the script and fixture before any observed total. Nothing observed is computed in the gate except the exact expectation E, as in T724.

## Question

Opening pairs tie a line's first word to the first word of the line above (T658, T721, T724). Words straight above each other inside a line do not pair (T708). The right margin is ragged. If the habit is a glance at where the run above began, line-final words should not pair with the line-final word above. If it is any vertical glance at a line edge they should.

## Units

T343's rows, as in T721 and T724: consecutive lines of one paragraph on one page, the lower line not a paragraph start and the upper line not a paragraph end. The pair is each line's last readable word (the last word the reader's loader keeps), upper then lower. Classes are T658's 12 first-glyph classes (`classify`). ZL3b-n is primary, IT2a-n beside.

## Statistic

T721's seven-pair total (y>o, y>d, o>q, d>q, s>q, q>ch, q>sh, upper then lower) with the lower words exchanged among the units of the same page, exact `t705_break.expected`, 10,000 exchanges, `Random(759)`, upper-tail p = (1 + number of draws at or above the observed total) / 10,001. The simulated mean must match the exact total within four standard errors. O/E interval: 2,000 whole-page bootstrap draws, `default_rng(759)`, percentiles 2.5 and 97.5.

## Power gate (run first)

T739's binomial plant, which T739 recommended. For each reading, 20 fresh exchanges of the real units. Each takes a goal drawn as Binomial(n, 1.37 E / n), n the number of line pairs, and T708's plant pushes the copy to that total (a goal at or below the copy's own total leaves it as drawn). Detected when p < .05 against the exchange null. A reading detected in fewer than 16 of 20 is untestable. A plant that cannot reach its goal counts as not detected. False positives on the 20 fresh unplanted copies are reported. The gate is on the primary statistic only. The beside rows are not gated.

## Verdict (ZL3b, primary)

| Verdict | Rule |
|---|---|
| untestable | gate under 16 of 20 |
| pair | p < .05 and O/E > 1 |
| do not pair | gate passed, p >= .05 and the interval's upper end under 1.2 |
| mixed | anything else |

IT2a is scored the same way beside and does not change the ZL3b verdict.

## Beside (same exchange, Random(759), same bootstrap; not gated)

* Each line's last glyph in place of its first glyph (the class of the last glyph of the last word).
* Line pairs whose word counts differ by at most one (near) against the rest (far), each exchanged within pages inside its own subset. "Within one word in length" is read as word counts, not glyph counts.
* Same-class pairs (O and E per class, total O/E) for each of the four unit sets.
* O and E for each of the seven pairs.

## Fixture

T721's fixture (which runs T708's), a toy set checks every unit, the first-glyph and last-glyph rows and the near split against hand-written lists, eight verdict cases, the 16-of-20 threshold and the binomial mean. `--mutate=lastglyph` (primary classes from last glyphs), `strict` (upper end at or under 1.2), `cut` (15 of 20) and `any` (a deficit counts as pairing) each fail it.

## Run

`scripts/t759_run.sh gate ZL3b` and `gate IT2a` in parallel, commit, then `score` for each, then `report`. Two processes at nice 10.
