# T820 plan: could the opening-tie statistic of F764 and F777 see a tie in generated text?

Written before any text was generated or scored. Exploratory: it comes after the F764 and F777 verdicts. Generated text only.
No solver, no decoding, no Voynich statistic recomputed; the manuscript enters as numbers the findings quote.

## Hypothesis

T666 and T683 refuted two cipher-scribe generators because the generated texts keep the opening tie small (median MI z about
-0.2 to 4.0 against Voynich 15.3 A, 11.6 B; bar 5). Neither plan scored MI z on a text where a tie is known to be present
(F905, T803). If the scorer cannot reach the bar even with a known tie of the manuscript's size, the refutations are not backed.
If it clears the bar at a modest planted rate, the refutations stand as measured.

## The scribe's habit that is planted

A 15th-century scribe who, as he starts a new line, looks at the first glyph of the line above and, for a fraction of lines,
copies one of T658's seven pairs: y above o or d; o, d or s above q; q above ch or sh. He writes the lower glyph as the
opening glyph of the line, whatever his tables would have given. The rest of the word is unchanged. The copying is added on
top of each generator; the generator's own choices (glance, avoidance, tally, breaks) are untouched.

## Generators (T666's and T683's own code, imported, not edited)

| Name | Code | Setting |
|---|---|---|
| g1 | `t666_glance.Glance` | w 0 (T649's arm c) |
| g2 | `t666_glance.Glance` | w 2, the strongest T666 weight |
| g3 | `t683_glance.Glance` | order before, w 2, v 2, the cell with the highest MI z in both sections (A 3.5, B 4.0) |

Seeds 980-984, sections A and B, as in the originals. Scorer: `t649_report.beside`, which T666 and T683 both used (MI z from
`t549_glance_habits.openings`, q above ch from T643's exact count). The wrapper is `scripts/t820_plant.py`; it subclasses
each Glance and wraps only `open`: it calls the generator's `open`, then may replace the first glyph of the returned opener.

## Planted rate

Planted rate p = planted line openings divided by later line openings. A copy can only happen when the line above opens with
y, o, d, s or q (the eligible share e). Stage 1 generates rate 0 texts and records e per generator and section (median over
the five seeds). Stage 2 gives each later line a planted copy with probability min(1, p / e) when it is eligible, so the
expected rate over all later lines is p. The realized rate is reported for every text. When eligible, the pair is chosen
uniformly among the seven pairs whose upper glyph is the opener above (as written, so chains y, o, q, ch can occur).

Grid, fixed now: p in 0, 2, 5, 10% (the issue's rates); and, exploratory because the issue's grid may stop short of the
manuscript's tie size, 15, 20 and 30%. The planting stream is `Random` seeded from a master `Random(820)`, one draw per
(generator, section, rate, seed) in sorted order; the draws are written to `results/t820/seeds.csv`.

## Voynich tie size and the bar

* Bar: median MI z above 5, the rule of F764 and F777 ("cannot if no cell brings the median MI z above 5").
  Also reported: 0.8 of Voynich (12.2 A, 9.3 B), the pass line of those findings.
* Tie size, primary: pooled seven-pair O/E (T666's `seven`, observed over T658's exact mean) at or above 1.41, the mean of
  T658's seven ZL3b ratios (1.27, 1.28, 1.39, 1.36, 1.26, 1.70, 1.64). Secondary: q above ch O/E at or above the findings'
  1.68 (A), 1.71 (B). q above ch has about 8 expected counts in a generated text, so it is noisy; the pooled ratio leads.
* R*: the smallest grid rate at which the median pooled seven-pair O/E over five seeds reaches 1.41, per generator and
  section.

## Controls, run first, output kept even if they fail

1. Rate 0 texts of g1, g2 and g3 reproduce the original run records (`results/t666/runs`, `results/t683/runs`): later and all
   opener counts, lines, log, pair count, recovered, and the beside record's MI z, q above ch and expected, all equal.
2. Planted count: at every planted text the number of later lines whose opener pairs with the opener above, minus the same
   count at rate 0, is at least the number of planted copies minus what the generator itself pairs by chance; checked as
   planted copies > 0 at p > 0 and realized rate within 25% (relative) of p for p >= 5.
3. The wrapper changes nothing at p 0: texts byte-identical to a run of the generator without the wrapper (g1 and g3 checked
   by running the generator's own `open` path through the unwrapped class and comparing dumps).

If control 1 or 3 fails, no planted text is scored and the verdict is control-failed.

## Decision rule

Per generator and section, count seeds at R* (and at each grid rate) with MI z above 5.

| Outcome | Verdict |
|---|---|
| At R*, MI z above 5 in at least 4 of 5 seeds, for every generator and section | favored: the statistic sees a tie of the manuscript's size; F764 and F777 are backed on this point; report the smallest rate that clears the bar |
| At R*, MI z above 5 in at most 3 of 5 seeds for some generator or section, with R* reached | refuted: the scorer cannot see a tie of the manuscript's size; the refutations lack a working gate there |
| R* not reached by 30% | undecided on tie size; report the smallest rate with MI z above 5 in 4 of 5 seeds anyway |
| A control fails | control-failed |

Anything chosen after seeing the results is labeled exploratory. findings.csv is not edited.

## Amendment 1 (after stage 1 controls, before any planted text was generated or scored)

Control 1 compares the beside MI z, q above ch and expected with an absolute tolerance of 1e-9, not equality. Three g1 texts
(A 982, B 983, B 984) differed from the original beside files only in the 16th digit (for example 0.43052499875417616 against
0.43052499875417627), a float rounding difference between machines. Texts, run records and counts are equal exactly.
