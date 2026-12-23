# T1336 · T635's opening tie reproduces

**Verdict: supported.** All 17 deciding values from F710 match, and T635's rule gives **partial**.
All 196 numbers in `t635.md` match too. Both tolerance bands give the same result.

| Section | Reading | Unequal-initial MI z (T635) | Gallows O/E inside | Pairs above 1.3 |
|---|---|---:|---:|---:|
| A | ZL3b | 7.76 (7.46) | 0.446 | 10/10 |
| A | IT2a | 8.38 (8.15) | 0.495 | 10/10 |
| B | ZL3b | 12.06 (12.22) | 1.070 | 10/10 |
| B | IT2a | 11.68 (11.81) | 1.063 | 10/10 |

Counts, analytic expectations and ratios match exactly. The z values come from 2,000 new draws
and sit inside the bands. ZL across paragraph breaks: A 5 against 26.9, B 31 against 101.5.
ZL B inside paragraphs: 52 against 48.6.

[Plan](plan.md) · [Checks](checks.csv) · [Unstated steps](unstated.csv) · [Counts](counts.json)

## Unstated steps

My first pass followed only T635's documents and missed several cells
([first-pass counts](first-pass/counts.json)). T635's code settles five points. Reverting all
five reproduces the first pass exactly. The verdict is judged under T635's choices.

| Step | T635's code | My first pass | Effect of my choice |
|---|---|---|---|
| A line's opening | First word of `a-z` only. Lines with no such word are dropped. | First token, `?` kept | IT2a A gallows O/E .495 → .457. ZL A .446 → .407. ZL B across expected 101.5 → 103.4. |
| Paragraph start | `<%>` or an `@` locus | `<%>` only | IT2a B MI z 11.7 → 11.6, gallows O/E 1.063 → 1.061 |
| First kept line of a page | Always paragraph-initial | Only with `<%>` | None on F710 |
| Tags other than `<->` | Removed | Turned into a break | None on F710 |
| Rosettes page `fRos` | Skipped by the page-name pattern | Counted in ZL3b B | ZL B inside expected 48.6 → 48.8, gallows O/E 1.070 → 1.066, across expected 101.5 → 101.9 |

Each effect is measured with the other four steps as T635 has them. The call stays partial and
all directed pairs stay above 1.3 under the first pass too.

`fRos` carries `$L=B` in ZL3b and has no lines in IT2a. T635's documents do not say it is left out.

## Text slip

`findings.csv:711` (F710) says "MI z 8.2 A". `results/t635/t635.md:37` has +8.148, which is 8.1.
`results/t635/README.md:12` rounds it to 8.15, and the ledger rounded that again. It changes no
call.

## Scope

- Recomputed: every F710 number and every `t635.md` cell.
- Not recomputed: T586's own ZL controls, which F710 cites but does not quote.
- T635's scripts were read after the first-pass commit (`83c3b121`) and were not run or imported.
- The ten pair lists match `results/t586/t586_A.json` and `t586_B.json`.
- The expectation formula matches every order of a synthetic page. Without self-exclusion it fails.

## Independence and deviations

- Before the first-pass commit I read only the five allowed items. I did not open notes from the
  earlier T586 recount, and I do not remember T635's code.
- Run on macmini-m5-pro with python3.14, not surface-laptop-4 with 3.10.
- The coordinator ruled that the issue's tolerance decides. The ruling came after a 50-draw
  timing run and before the first full count.

## Commands

Run from the repo root.

| Command | Exit |
|---|---:|
| `nice -n 10 python3.14 -I -B scripts/t1336_recount.py ~/Source/voynich-log/dl/ivtff results/t635/t635.md results/t1336` | 0 |
| The same with another output folder | 0 |
| `cmp` of `counts.json`, `checks.csv`, `unstated.csv` between the two runs | 0, 0, 0 |

The first pass is the script at `83c3b121`, run as `t1336_recount.py <ivtff folder> <out.json>`.

Input SHA-256: ZL3b-n `bf5b6d4a…`, IT2a-n `7f27a8b0…`.
