# T767 plan: does a paragraph's second line pair with the text after the gallows head?

Fixed before any observed total. Script `scripts/t767_head.py`, run by `scripts/t767_run.sh`. Issue #370 gives the rule; this file fixes the readings it leaves open.

Seen before fixing: the head word's class per paragraph, the number of units per page, and the lone-gallows heads. No count pairs an upper candidate with line 2's opener.

## Units

- Text: ZL3b-n (decides) and IT2a-n (beside), read as written by T762's loader. A rare-glyph code or a braced group holding one is one glyph; `?` is one glyph.
- Paragraphs: T760's split (`<%>`, `<$>`, page change). A paragraph counts if its first line carries `<%>`, it has at least two lines, and T760's `classify` calls its first word gallows: p, t, k, f or G (bench gallows or a rare ornate code). `@` lines without `<%>` are not heads, as in T760.
- Lower: T658's class of the first glyph of line 2's first word. A paragraph whose line 2 opens on `?` drops from both candidates.
- Candidate (a): T658's class of the first glyph of line 1's second word, counting only words that do not start with `?`.
- Candidate (b): T658's class of the glyph that follows the head word's first glyph. A lone gallows head, or `?` in that place, has none.

Each candidate is scored on every paragraph where it is defined, so the two sets differ slightly.

## Statistic

- Total count of T658's seven pairs (y>o, y>d, o>q, d>q, s>q, q>ch, q>sh), upper candidate above lower opener.
- Null: lower openers exchanged among these paragraphs within page, 10,000 draws, `Random(767)`. p is the upper tail, (1 + draws at or above O) / 10,001.
- E is the exact expectation under the exchange. A page with one unit cannot move; it adds the same to O and to the null, so it pulls O/E toward 1.
- O/E interval: central 95% of 2,000 page draws, `Random(767)`.

## Gate (exchanged data only)

For each candidate and reading, 20 exchanged copies. Each gets a planted total drawn from Binomial(n, 1.37 E / n) (T739), n the candidate's paragraphs; a goal at or below the copy's own total leaves it as drawn. Swaps are T708's plant. A copy counts as detected if its plant completes and its p is below .05. Fewer than 16 of 20: untestable.

## Verdicts

- Per candidate, on ZL3b: **carries** if testable, p < .05 and O/E > 1; **does not carry** if testable otherwise; **untestable** if the gate fails. An untestable candidate's numbers are still printed.
- If both carry: paired page bootstrap of O/E(a) - O/E(b), 2,000 draws over the pages of either candidate.
- Hypothesis: **supported** if either candidate carries; **refuted** if both are testable and neither carries; else **undecided**.
- The head's own gallows is not scored: none of the seven pairs starts from a gallows, so its total is zero by construction.
- Beside, with no verdict: Currier A and B; IT2a; O/E per pair; the paragraphs whose head is a lone gallows word.

## Checks

The `fixture` phase reads a toy transcription with one paragraph per rule (second word past a `?`, lone head, bench head, rare-code head, non-gallows head, one-line paragraph, `@` line, `?` opener below) and runs T739's own fixture. Each of `--mutate=gallows`, `skip`, `strata` and `cut` must make it fail. After scoring, an independent parser recounts O and E.
