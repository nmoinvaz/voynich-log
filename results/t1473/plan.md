# T1473 · Correction of the boundary census

This is a correction by the author of T1017. T1451 is the independent
recount. Freeze the rule from #1076 before scoring and commit toy
checks before calculating totals. Use the original plan and report,
the T1017 tables at d38d6bac and the T1451 comparison, path tables
and report at 3c519b5f28068afdcb36954f7b6cd5395a0df2e5.
Do not change either census.

| Distinct readers including shared parsers | T1017 filing | Target for filing | Allowed absolute error |
|---|---:|---:|---:|
| Readers | 101 | 120 | 2 |
| Any fixture join | 100 | 119 | 2 |
| Drawing or comma | 69 | 86 | 2 |
| Drawing | 60 | 77 | 2 |
| Comma | 21 | 22 | 2 |
| Nonzero combined net in an A/B cell | 62 | 78 | 2 |

Supported if every corrected filing count at 27b5db70 falls within
the inclusive bounds, refuted if any falls outside. Report unresolved
checks explicitly. The full range through 0c2b0cd8 is descriptive.
Count a file once if any path qualifies. Drawing includes both arrow
and tilde. Only the any-join column includes the artificial interior
paragraph end by itself. Nonzero uses the combined split on ZL3b or
IT2a, A or B. Use DATA/ivtff and check the source digests. No finding
scores or exposure counts will be recalculated.

Read each disagreement in compare.csv against the cited parser and
caller at the applicable revision. Preserve both original and blind
classifications, T1451's ruling and the correction with evidence.
Prefer T1017's explicit definitions over implementation accidents.
Use its tokenization stage, active calls including indirect runners,
available named options, and the actual input frame as primary.
Count both readings of each choice below, varying one at a time in
each scope. Record effects even for unchanged totals.

| Choice | Primary | Alternative |
|---|---|---|
| Shared readers | Include executable paths through in-range callers | Restrict to narrower shared coverage of T1017 |
| Unset switches | Only available conventions | Include latent parameters |
| Later discard | Classify at production of word fields | Require an accepted fused word |
| Partial readers | Include first word, exclude first glyph alone | Include both and show neither |
| Partial-reader net | Tokenization before selection | Selected first word only |
| Shared frame | In-range invocation | Native reader loci |
| Decoding boundary | T1017 exclusion | Include disputed parser as a sensitivity only |
| Whole-file cells | T1017 input frames | T1451 whole-file per layout |
| Minimum input | Adapt fixture and restore real threshold | Literal short fixture |

Reconcile each path before aggregating per script. Give file and
line for each dispute, including missing readers, options and cell
effects. Include all failed comparisons in checks.csv. Keep the
correction, sensitivity counts, sources and limitations in README.md
and reconciled.csv. Check toy cases and deliberate mutation. Require
identical bytes on two runs. Use one serial process at niceness 10
with the standard library.
