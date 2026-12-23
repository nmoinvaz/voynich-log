# T1390: recount of T162

**Verdict: supported.** Under the reviewed code's conventions every deciding value matches to the last
printed digit, and T162's call follows from its rule. ZL3b's glyph-matched Mantel-Haenszel odds ratio is
1.4973668853 in A (8 strata) and 1.1515973458 in B (10 strata), both under the 1.5 bar, so "detachable"
fails and F164 (refuted) stands. The Latin flourish control was not run (out of scope).

The call at A is fragile: it hangs on the third decimal and on three unstated parse steps (below).

| Value | T162 | Recount (letters inside `{...}` kept) |
|---|---|---|
| A strata | 8 | 8 (ch d o q s sh t y) |
| A MH OR | 1.4973668853092226 | 1.4973668853092224 |
| B strata | 10 | 10 (ch d l o p q s sh t y) |
| B MH OR | 1.1515973457595519 | 1.1515973457595519 |
| A bootstrap CI | 1.2699 to 1.7999 (200 draws) | 1.2713 to 1.7826 (2,000 draws) |
| B bootstrap CI | 1.0125 to 1.3659 | 0.9823 to 1.3530 |
| A closed (RBG, exploratory) | | 1.262 to 1.776 |
| B closed (RBG, exploratory) | | 0.984 to 1.347 |

Deciding rows: 10 of 10 pass in `checks.csv` (strata, OR at full precision, 3 dp, 2 dp, below-bar, A and B).
Not deciding: 26 rows (T156 table counts, shares and Fisher p, bootstrap bounds); all pass. `checks.csv`
holds no failing case.

## Loader

The committed loader (brace letters kept) reproduces the logged values. Since it reproduces the logged
values to the last digit and the deleted-letters reading does not, T162 ran with brace letters kept
(T155, same day, 2026-12-18, is the change that kept them). With brace letters deleted the ORs are
A 1.4393 and B 1.1444 (`checks_braces_deleted.csv`), which do not match; the call is the same.

## Digit that decides

A's OR is below 1.5 only at the third decimal (1.497). `results/t162_169.md:5` prints it as `1.50`, which
reads as at the bar. F164 prints `1.497`. The recount compares the full float (1e-9) and the sign of
OR - 1.5.

## Blind first pass

`plan.md` was written before any count. The blind pass (`blind_K.json`, `blind_D.json`, sha256 in
`blind.sha256`) read no reviewed script and gave A 1.5092 (K) or 1.4288 (D) and B 1.1470 or 1.1363. Six
deciding values failed in each reading (`blind_checks_K.csv`, `blind_checks_D.csv`). Strata counts
(8 and 10) matched blind. After reading `t162_169.py`, `t156_161.py` and `t130_133.py`, the reviewed
conventions were switched on; no tolerance changed.

## Unstated steps

Effects (`unstated.csv`), one step flipped at a time from the reviewed baseline.

| Step | Reviewed convention | Where | A OR | B OR | A call flips |
|---|---|---|---:|---:|---|
| Unreadable tokens (`?`, `'`, `@..;`) | dropped before positions, so the next readable word is line-first | `t130_133.py:20` | 1.5092 | 1.1513 | yes |
| Vocabulary for "is a word" | mid-line words of the same language | `t162_169.py:42,45` | 1.5104 | 1.1938 | yes |
| Glyph units | `cth ckh cph cfh ch sh` are single glyphs | `t130_133.py:20`, `vx.py:75` | 1.6220 | 2.7176 | yes |
| Brace letters | kept | `t130_133.py:19` | 1.4393 | 1.1444 | no |
| Paragraph start | `<%>`, marker `@`, or first line of a page; `<$>` unused | `t156_161.py:17` | 1.4974 | 1.1530 | no |
| Line with no readable word | skipped, not a paragraph start | `t130_133.py:21` | 1.4974 | 1.1530 | no |
| `<~>` | deleted, neighbors join | `t130_133.py:19` | 1.4974 | 1.1458 | no |
| Loci with other markers | skipped | `t130_133.py:15` | 1.4974 | 1.1516 | no |
| Mid-line words | every word after the first of every line, including paragraph line 1 and last words | `t162_169.py:42` | | | |
| One-glyph words | out of both sides | `t162_169.py:43,47` | | | |
| Stratum floor | 20 words each side, after the one-glyph cut | `t162_169.py:48` | | | |
| Bootstrap | 200 draws, words resampled within stratum, `boots[5]`, `boots[194]`, one shared `Random(2)` stream | `t162_169.py:50-54` | | | |

The task row and report leave all of these unstated. Three of them move A across 1.5. "All blind
conventions together" gives A 1.5092 and B 1.1470 with brace letters kept (call at A flips).

## Notes

- A's bootstrap interval (1.27 to 1.80) holds 1.5. The call rests on the point estimate 0.003 under the bar,
  as T162's rule is written; the data do not exclude an OR of 1.5 in A.
- B's lower bound: the logged 1.0125 comes from 200 draws. At 2,000 draws it is 0.982 and the closed
  interval is 0.984, so B's interval holds 1. Within tolerance of the logged bound (0.078), and it does not
  change the call, since B's OR is far under 1.5.
- T156 table (non-deciding): line-first counts and shares reproduce for every printed row and the pooled
  rows (1,295 and 1,912; 84.8% and 86.1%), mid-line pooled counts 9,024 and 19,869, Fisher p to two
  digits, ordinary-word shares 80.6% and 86.7%. The ordinary-word column is the share of mid-line tokens
  whose type occurs more than once, not the share with a word remainder.
- `recount_run1.json` and `recount_run2.json` are byte-identical.

## What ran

From `~/v/vr`, data in `~/w993/dl`:

```sh
nice -n 10 python3 -I -B -u ~/w993/scripts/t1390_recount.py ~/w993/dl results/t1390/blind_K.json braces=K
nice -n 10 python3 -I -B -u ~/w993/scripts/t1390_recount.py ~/w993/dl results/t1390/blind_D.json braces=D
nice -n 10 python3 -I -B -u ~/w993/scripts/t1390_recount.py ~/w993/dl results/t1390/recount_run1.json rev=1 braces=K
nice -n 10 python3 -I -B -u ~/w993/scripts/t1390_recount.py ~/w993/dl results/t1390/recount_run2.json rev=1 braces=K
nice -n 10 python3 -I -B -u ~/w993/scripts/t1390_recount.py ~/w993/dl results/t1390/recount_D.json rev=1 braces=D draws=0
python3 -I -B scripts/t1390_checks.py results/t1390/recount_run1.json results/t1390/checks.csv
python3 -I -B scripts/t1390_unstated.py ~/w993/dl results/t1390/unstated.csv
```

## Departures from plan.md

- The plan measured the bootstrap SE from sets of 2,000 draws. Once the code showed 200 target draws, the SE
  came from 20 sets of 200 draws and was scaled by sqrt(200/2000) for the 2,000-draw value, as the plan's
  SE_t formula says. Tolerance: 4 x sqrt(SE_t^2 + SE_o^2) + 0.005.
- The Latin flourish control and the Fisher p of the T156 pooled rows were not named in the plan; the
  second is non-deciding.
- Files were not committed; nothing was pushed (no credentials, per the brief).
