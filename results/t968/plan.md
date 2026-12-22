# T968 plan · independent recount of T956 (#571)

## Rule (from #571, fixed before running)

Rebuild, from `results/t956/README.md` and the rule on #559 only, the H assignment of every f115r
locus in ZL3b-n, IT2a-n and GC2a-n in native file order, the paragraph splits, the per-paragraph
hand, the runs, the switch locators and the token counts by hand under T442's tokenization.

Verdict: `supported` if every assignment, paragraph and count reproduces exactly; `refuted` if one
fails under this reading, with a concrete case; `undecided` if a check cannot run.

## Order

1. Commit this plan.
2. Write `scripts/t968_recount.py` and run it. It reads only the three transcriptions.
3. Only then read T956's CSVs and scripts, and write `scripts/t968_compare.py`.
4. Run both stages twice and require byte-identical outputs.

Already read before this plan: the README, the rule on #559 and its closing table, and
`scripts/t442_ivtff.py` as the definition of T442's tokenization. No T956 script or CSV.

## Parse defaults

| # | Step | Default |
|---|---|---|
| 1 | Input lines | UTF-8, 1-based file line numbers; `#` lines are not loci |
| 2 | Comments | `<!...>` is removed before looking for tags or paragraph marks |
| 3 | Page state | reset at each page header; `$H=@` starts unset |
| 4 | `<@H=n>` | n in 1-5 sets the whole locus and carries forward; `<@H=@>` unsets the same way |
| 5 | Bad tags | other `<@H` forms, or two different values in one locus, are flagged; the locus and the state become unset |
| 6 | P locus | locus type starts with `P` |
| 7 | Paragraph start | first P locus, a P locus holding `<%>`, or one whose previous P locus held `<$>`; locator `@` ignored |
| 8 | Paragraph hand | recoverable only if every P locus has the same hand 1-5 |
| 9 | Run | maximal stretch of consecutive P loci, in file order, with the same assignment |
| 10 | Switch | a P locus whose known hand differs from the last known hand before it on the page |
| 11 | Tokens | T442: first alternative of `[a:b]`, braces dropped, comments and tags removed, cut at `.` `,` `<->` `<~>`, spaces ignored, empty tokens dropped, unreadable forms kept |
| 12 | Line vs paragraph | line: tokens of every P locus with a known hand; paragraph: only loci of recoverable paragraphs |

## Not recomputed

T956's gate (digests, T689's page list, T729's tag count, synthetic fixtures, the late mutant) and
T689's filtered sample of 459 words are outside this rule. Input SHA-256 digests are recorded.

No decoding of the manuscript is attempted.
