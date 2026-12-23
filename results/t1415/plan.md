# T1415 plan: recount T252 (rare words as two common words)

Written and pushed before any count.

## What was read before this plan

- Issue #1018, results/t252.md, tasks.csv row T252 and findings.csv row F252.
- A search of the two ledgers for "T252" and "F252" also printed the rows T266, T267,
  T289, T339, T489, T529, T540, T835, T842, T858 and F267, F291, F361, F928, F952.
  F267 repeats 33.2% and 41.2% as its "parts >= 1" values.
- The header and first two pages of ZL3b-n.txt, for the format.
- The session's memory index, whose lines mention loader habits of other scripts
  ("clean() keeps ? words", "`<->` joins words").
- In earlier tasks this runner read t201_205.py, t156_161.py, t162_169.py, t184_192.py,
  t177_183.py, t193_200.py, t062_burst.py, vx.py and the T142 and T146 scripts.
  None is t252_joins.py. None was opened in this task.
- t252_joins.py, its imports and T252's logs are not opened until the blind counts are pushed.

Solver at this checkout: 73d38a1c. No solver is called.

## Data

`~/Source/voynich-log/dl/ivtff/ZL3b-n.txt`, sha256
bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc.

## Parse (primary blind reading)

1. A page header `<fN> <! ... $L=A ...>` sets the page's text to A or B. Pages without `$L` are skipped.
2. Keep locus lines whose locus type starts with `P` (paragraph text).
3. Remove `<!...>` comments. Turn `<->` and `<~>` into a word break. Remove every other `<...>` tag.
4. `[x:y:...]` becomes its first reading x.
5. `{...}` keeps its letters and drops the braces.
6. Split words at `.`, `,` and spaces.
7. Drop words that contain `?`. An `@NNN;` code stays and counts as one glyph.
8. Glyph units: `cth`, `ckh`, `cph`, `cfh`, `ch`, `sh`, else one character. Case and `'` are kept as read.

## Count, for A and B each

- Tokens, types, and each type's use count.
- One-use types: types used exactly once in that text.
- A one-use type splits if some split point between two glyphs gives a left and a right part that are
  each a type used 5 or more times in the same text. The two parts may be the same type.
- Share = splitting one-use types / one-use types.

## Variants (one change from the primary each, reported beside it)

| Name | Change |
|---|---|
| all_loci | keep every locus, not only `P` |
| brace_delete | `{...}` is removed with its letters (the issue's "as logged" loader example) |
| comma_join | `,` is removed, so its two sides form one word |
| char_units | split points between any two characters |
| q_keep | words with `?` are kept |
| at_drop | words with `@NNN;` are dropped |

## Unstated steps and the judging reading

The verdict is judged under the reviewed code's convention for every step the report and task row
leave open. The blind counts above are not replaced; each step where the code differs goes in
unstated.csv with its effect. If the logged values reproduce only with the loader as it ran when
T252 was logged, the verdict uses that loader, and the committed loader's values are reported beside.

## Checks and tolerances

No value here is drawn, so no standard-error tolerance applies.

| Row | Target | Tolerance | Decides |
|---|---:|---|---|
| A one-use types | 2,199 | exact | yes |
| A split share | 33.2% | recount rounded to 1 decimal equals it | yes |
| B one-use types | 3,229 | exact | yes |
| B split share | 41.2% | recount rounded to 1 decimal equals it | yes |
| 6 A examples, 6 B examples of the report | listed words | each is a one-use type of its text that splits | yes |
| A call: joins a Voynich feature | share - 5.4 >= 10 | call follows | yes |
| B call: joins a Voynich feature | share - 9.3 >= 10 | call follows | yes |
| A margin over the model | +27.8 points | recount share - 5.4 within 0.1 | yes |
| B margin over the model | +31.9 points | recount share - 9.3 within 0.1 | yes |

The 0.1 is half a last digit from the printed model share plus half from the printed margin.

Beside, no verdict: F252's "a third (A) to two-fifths (B)"; its caveat that o, s, y, ol and or are
common types; the order in which the report picks its examples.

Out of scope, taken as printed: German window hybrid 5.4% and 9.3% (1,807 and 2,273 one-use types),
Latin 1.2% and 2.3% (1,741 and 3,240), so also "5-9%" and "1-2%" in F252.

## Decision rule

- supported: every deciding row passes and the calls follow.
- refuted: a deciding row fails under the judging reading, with a concrete case.
- undecided: a check cannot run.

## Run

`scripts/t1415_recount.py`, Python standard library, `python3.14 -I -B`, one process at `nice -n 10`.
Two runs, compared with `cmp`.
