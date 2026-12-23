# T1366 plan: independent recount of T191 (F193)

Written before any count.

## What was read

- The T191 section of results/t184_192.md, T191's row in tasks.csv and F193 in findings.csv.
- Issue #969 and the coordinator's brief.
- Not read before the blind counts are pushed: scripts/t184_192.py, its imports, T191 logs.
- Exposure: in T1352 and T1360 the runner read t201_205.py, t156_161.py, t162_169.py and vx.py.
  None is T191's script. The parse below is written fresh.

## Parse

1. File: ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt.
2. Page language is `$L` in the page header. Pages without `$L=A` or `$L=B` are left out.
3. Only loci whose type starts with `P` are used.
4. A paragraph runs from a line holding `<%>` to the next line holding `<$>`, on one page.
5. Inline comments `<!...>` and the `<%>`, `<$>` markers are removed.
6. `<->`, `<~>`, `.` and `,` break words.
7. `[a:b]` takes the first reading. Braces `{}` and apostrophes are removed.
8. `@nnn;` counts as one glyph.
9. A word holding `?` is dropped after the line's first word is removed.
10. Glyphs: `cth ckh cph cfh ch sh` are one glyph each, every other character is one glyph.

## Count

- Paragraphs of 4 or more lines.
- Every line's first word is excluded.
- Line 2 mean: total glyphs over total words, pooled over all paragraphs, for line 2.
- Lines 3+ mean: the same over lines 3 to the end.
- Difference: line 2 mean minus lines 3+ mean.
- Null: in each draw, each paragraph takes one line at random (uniform) from lines 2 to the end
  as line 2; its other lines from 2 on are lines 3+. Pooled difference as above.
- p = (1 + draws with difference >= observed) / (1 + draws), one-sided, 1,000 draws.
- Generator: Python `random.Random`, seed 1366, a fresh one for each language, A then B.

## Tolerances

| Value | Rule |
|---|---|
| Paragraph counts | equal |
| Means and differences | equal when rounded to the printed 2 decimals; -0.00 equals 0.00 |
| p, printed to d decimals | within 4 * sqrt(SE_target^2 + SE_own^2) + half of 10^-d |

SE_own = sqrt(p(1-p)/1000) at the recount's p. SE_target = SE_own * sqrt(own draws / target draws),
both 1,000. If either p is 0, 1 or 1/1001, both SEs are sqrt(pbar(1-pbar)/n) with
pbar = (hits_target + hits_own + 1)/(n_target + n_own + 2). The issue states this rule.

## Deciding rows

All of these, for A and B:

- paragraphs (207, 285)
- line 2 mean (4.02, 4.45)
- lines 3+ mean (4.02, 4.46)
- difference (-0.00, -0.01)
- p from the report (0.689, 0.772)
- p from F193 (0.69, 0.77)
- F193's means, which repeat the report's
- the call: no gradient in A and in B, where a gradient is a difference >= 0.1 with p < 0.01

## Verdict

supported if every deciding value matches and the call follows. refuted if one fails, with the
concrete case. undecided if a check cannot run. A step the report and task row leave open is judged
under the reviewed code's convention, read only after the blind counts are pushed, and listed in
unstated.csv with its effect.

## Runs

python3.14 -I -B, standard library, one process, nice 10, on the macmini. The issue names Python
3.10 on surface-laptop-4; the coordinator moved the task here.
