# T1062 plan: independent recount of T817

Committed before any check. Read so far: issue #665, `results/t817/README.md` and `plan.md`,
the rule and comments on #420, `results/t806/plan.md` and the #409 issue body, and the first
40 lines of ZL3b. No reviewed script has been opened.

## What is rebuilt

- B's lines from ZL3b and IT2a: every P locus on `$L=B` pages.
- Certain (`.`) and doubtful (`,`) spaces in ZL3b.
- Length residuals: length less the page mean, then less the mean at the word's line position
  (positions pooled over the file, redone in every draw).
- E1, E2, E3 (mean residual product k apart, less its null mean, over the mean squared residual)
  and D = E1 - (E2+E3)/2.
- Null: words exchanged within page x first unit x paragraph-first line, 999 draws,
  p = (1 + draws at or above observed) / 1000. My own seed, `random.Random(1062)`.

## Cells judged

| Reading | Eligible words | Pairs 1 apart | E1 | D |
|---|---:|---:|---:|---:|
| ZL, certain spaces only | 15363 | 11899 | +.067 | +.066 |
| ZL, doubtful spaces joined | 13746 | 11236 | +.074 | +.069 |
| IT2a, all pairs | 15066 | 12540 | +.096 | +.093 |
| ZL, all pairs | 15363 | 12815 | +.095 | +.097 |

Also checked, reported beside: E2, E3, p, and the 1,634 doubtful of 23,188 B separators.
The gate arms use the reviewed seed's plants and are not rerun; the hypothesis states no gate number.

## Decision

- supported: every word and pair count in the table is exact, and every E1 and D rounds to the
  printed 3 decimals.
- refuted: one fails under the reading below, shown with a concrete case.
- undecided: a check cannot run.

E1 and D carry null noise from the 999 draws, which a new seed changes. Each cell is judged at
seed 1062. The spread over 20 further seeds and the exact null mean are reported beside it, so a
failure from the seed alone is named as such.

## Reading used for the blind pass

`@nnn;`, ch, sh, cth, ckh, cph, cfh are one unit each. Other characters are one unit each.
A comma is a space except where the rule says otherwise. `[a:b]` takes `a`. Braces and
apostrophes are dropped. `<->` and `<~>` are drawing gaps. Other `<...>` tags are removed.
A word with `?` is kept in place and is not eligible. Eligible words run from the 3rd to the
second-last of a line and touch no drawing gap. Paragraph-first is a line carrying `<%>`.

## Order

1. Commit and push this plan.
2. Write `scripts/t1062_recount.py` from the text above and push its blind output.
3. Read the reviewed scripts. Adopt their convention for each step the plans leave unstated,
   list it in `unstated.csv` with its measured effect, and judge under it.
4. Two byte-identical runs, `checks.csv`, README.
