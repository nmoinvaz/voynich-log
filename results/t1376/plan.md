# T1376 plan: independent recount of T158 (issue #979)

Written and pushed before any count. Python 3.10 standard library, one process at below-normal priority.

## What I read before this plan

- Issue #979 body, the T158 section of `results/t156_161.md`, the T158 row of `tasks.csv`, F160 in `findings.csv`.
- The closing summary of #954 (T1351, recount of T159): its text slips only, not its scripts.
- My own handover notes on the same ZL3b reader family (paragraph start, word filter, tag removal).
- Not read: `scripts/t156_161.py` and everything it imports. They are read only after the blind pass is committed.
- Environment: solver standing rule does not apply (no solver run); `git log -1 --format=%h -- solver` is not needed for this stdlib-only task.

## Target values (T158 section, F160)

| Row | First-line words | Mean | Lines 2+ | Mean | Diff | p |
|---|---:|---:|---:|---:|---:|---:|
| Latin padded control | 10,493 | 6.45 | 41,972 | 5.43 | +1.02 (1.0182264366720677) | 0.001 (1/1001) |
| Voynich A | 1,656 | 4.29 | 7,981 | 4.02 | +0.27 (0.2722907878433505) | 0.001 (1/1001) |
| Voynich B | 4,267 | 4.87 | 16,250 | 4.48 | +0.38 (0.3828238611166199) | 0.001 (1/1001) |

Call: display-like if longer by at least 0.3 glyphs with p < 0.01. A is just under (+0.27), B passes (+0.38), the padded control passes.
Reading of the Latin counts: 10,493 = 1,499 x 7 and 41,972 = 1,499 x 28, so 1,499 paragraphs of 5 lines of 8 words (first word of each line excluded). The 8-word line is named in F161/T159; the rest is fitted from these counts.

## Exact matches (no tolerance)

- Word counts: printed integers.
- Means: equal to the two printed decimals, computed from exact integer sums (Fraction, half-up rounding).
- Differences: equal to two decimals; also equal to the full float printed in the report within 1e-12.

## Draw-based values: the p of each row (1,000 draws, p = (hits+1)/1001)

Target p = 1/1001 for all three rows, so hits_target = 0 of 1,000 draws, at the floor.
Because the target is at the floor, each SE comes from the pooled value (rule of the issue):

- pbar = (hits_target + hits_own + 1) / (n_target + n_own + 2) with n_target = n_own = 1,000, hits_target = 0.
- SE = sqrt(pbar (1 - pbar) / 1000) for each side; SE_diff = sqrt(2) x SE.
- Match if |p_own - p_target| <= 4 x SE_diff + 0.0005 (half of the last printed digit of 0.001).
- With hits_own = 0: pbar = 1/2002, SE_diff = 0.001, tolerance 0.0045, so any hits_own <= 4 matches.
- Wherever a null hit count is reported it is `hits_own`; pbar is recomputed for each row from the own run.
- The statistic is not reported per draw, so there is no null mean or SD to compare.

## Deciding rows

Verdict rows: for A, B and the Latin control, the two word counts, the two means, the difference, and p. Also the three calls (A below .3, B at or above .3 with p < .01, control at or above .3 with p < .01).
Not deciding: sensitivity toggles and the exact null (reported beside).

Verdict rule from the issue: supported if every deciding value matches and the call follows; refuted if one fails under that reading with a concrete case; undecided if a check cannot run.
If the logged values reproduce only with the loader as it ran when the task was logged (letters inside {...} deleted), I judge under that loader, say so, and report the committed (keep-letters) loader's values beside it.

## Blind-pass conventions (frozen now; each is listed in the unstated-steps table with a toggle)

1. Text: `ZL3b-n.txt`; page header `$L=A` / `$L=B` gives the language; pages named `f<digits>[rv]<digits>?` only (fRos and other names skipped).
2. Lines: P-type loci only (`<fNN.n,<marker>P?>`, type letter after the marker `@ + = *`).
3. Per line: remove `<!...>` comments, `<%>`, `<$>` and other `<...>` tags without a gap; `[a:b]` takes `a`; letters inside `{...}` kept (braces dropped) in the primary reading, deleted in the toggle.
4. Words split at `.` and `,`. A word is kept only if it consists of a-z letters and `@NNN;` units; any other word (`?`, `'`, other symbols) is dropped, and the line stays. Lines with no kept word are dropped.
5. Paragraph: starts at a `<%>` in the line, or at the first P line of a page; it continues over later lines of the same page until the next start.
6. Glyph length: one per EVA glyph token (`cth ckh cph cfh ch sh`, otherwise one letter, `@NNN;` one). Toggle: one per character.
7. First line: first line of a paragraph, first kept word excluded. Lines 2+: all later lines, the first kept word of each line excluded. Mean = total glyphs / words, pooled over A (or B) paragraphs.
8. Null: per draw, each paragraph picks one line uniformly at random as "first" (a one-line paragraph picks its line). That line contributes words minus its first word to the "first" group; every other line, the real first line included, contributes words minus its first word to the "rest" group. Statistic = mean(first) - mean(rest). p = (draws with statistic >= observed + 1) / (1000 + 1). Seeds: `random.Random("t1376:<row>")`.
9. Latin: `Latin.xml`, verse `<seg>` text in file order, whitespace split; filtered to a-z words after lowercasing (letters = glyphs); lines of 8 words; paragraphs of 5 lines; as many whole paragraphs as the first N words give, N fitted to 1,499 paragraphs (the first 59,960 to 59,999 words). Padding: +1 glyph on every first-line word counted. Null as in 8.

Counted runs: this plan commits to the primary reading above; every toggle is reported with its effect, none replaces the primary by itself.
Mean differences are exact; nothing here depends on the Python version except the float `sum()` check, which I do with Fractions.
