# T1050 · Check the label and circular-text arms of T779

[Issue 653](https://github.com/nmoinvaz/voynich-log/issues/653) ·
[Original plan](../t779/plan.md) · [Parent method](../t776/plan.md)

Use only standard-library Python. No original imports or score files.
T793 and T1017 exposed me to loader choices earlier. I consulted the
source for conventions missing from the plans and will list them in
the report. Use the independent PCG64 stream from the preceding XML
recount with fresh bounded draws and page resampling.

| Reading and type | Starts | Usable | Prefix hits / 20 | Lexical hits / 20 | Lexical false prefix |
|---|---:|---:|---:|---:|---:|
| ZL label | 61 | 30 | 20 | 19 | 1 |
| IT label | 59 | 27 | 20 | 20 | 0 |
| ZL ring or circle | 12 | 3 | 9 | 19 | 1 |
| IT ring or circle | 12 | 2 | 8 | 20 | 0 |

| Label contrast | D | Lower | Upper |
|---|---:|---:|---:|
| ZL3b | +.027 | −.654 | +.766 |
| IT2a | −.131 | −.841 | +.535 |

Supported on exact counts and gate calls, and all six label estimates
within .0005. Refuted on a miss. Undecided if a check cannot run.
T779 remains exploratory. No ring D or secondary analyses.

## Freeze before measurement

1. Commit toy parsing of L, R, C and P, including an absent language,
   first-word rejection, one-sided groups and a known weighted contrast.
   A missing-stratum mutation must fail.
2. Build the pools and observed counts without computing observed D.
   Commit them and every planted gate before reading the label contrast.
3. Only for passing label gates, compute D and the page interval. Check
   generated CSVs by byte comparison.

Take plain first words beginning ch or sh with a remaining glyph. Match
to interior paragraph words without a drawing gap on either side. Use
language including none, prefix, length capped at six, and off-page
whole frequency bins 0, 1, 2–4, 5–19, 20+. Frequencies use all interior
words on tagged pages. Require two starts and five pool words. Weight
each eligible difference of mean log(1 + off-page rest count) by starts.

Draw 2,000 page samples with replacement using seed 779, rechecking
eligibility in each. Take linearly interpolated percentiles of defined
draws. For each arm use 20 copies seeded at 779000 plus index for prefix
plants and 779100 plus index for lexical plants. Draw within language,
matching length. Prefix plants sample a rest from interiors, lexical
plants a whole matched-prefix pool word. Reproduce the original limit
of 50 attempts to avoid the same page. Keep a unit lacking candidates.
Prefix requires lower endpoint above zero. Lexical requires both endpoints
to bracket zero. Require 16 correct in each arm and at most four false
prefix calls in the lexical arm. A failed gate is itself a recount target.
