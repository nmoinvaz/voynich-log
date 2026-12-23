# T1334: recount of T402's manuscript end lock

**Verdict: supported.** All four end locks and V follow from T402's rule under the reviewed code's
conventions. Scope is the manuscript only. The Bible languages, gibberish, Timm, Naibbe and Latin
groups were not recounted.

| Text | T402 | Recount | Difference | Tolerance | Exact mean, all starts |
|---|---:|---:|---:|---:|---:|
| ZL3b A | .777 | .77610 | -.00090 | .01579 | .77541 |
| ZL3b B | .807 | .80150 | -.00550 | .01676 | .80898 |
| IT2a A | .770 | .77219 | +.00219 | .01639 | .77376 |
| IT2a B | .808 | .80043 | -.00757 | .01730 | .80810 |

V is the ZL A value, the lower of the two ZL rows.

## Limits

- The tolerance is wide: about .016. It does not separate the readings below. Switching the symbol
  unit or the text types moves a mean by .011 at most, so passing does not pin those choices down.
- The plan records two rules. The issue's (4 SE of the difference plus half a digit) decides. The
  stricter 3 own SE from the runner's brief also passes all rows under the reviewed conventions.
- In the blind first pass, ZL A (.76554) and V **failed** the 3 SE rule (.00886, off by .01146).
  They passed the issue's rule. See `first_pass_checks.csv`; the T402 value is `results/t402/t402.md:7`.
- Exploratory, added after reading the code: replaying T402's seed 402 with its draw order gives
  .77679, .80674, .76964 and .80820, which round to all four published values.
- The issue names surface-laptop-4 and Python 3.10. This ran on a Mac with Python 3.14.

## Runs

Both from the worktree root, exit 0. The second wrote to a temporary folder. `cmp` found
`checks.csv`, `first_pass_checks.csv`, `unstated.csv` and `run.txt` identical.

    nice -n 10 python3.14 -I -B scripts/t1334_recount.py > results/t1334/run.txt
    nice -n 10 python3.14 -I -B scripts/t1334_recount.py <tmp>

`first_pass.txt` is the output of the script as first committed, before any T402 code was opened.
Its rows are unchanged in `first_pass_checks.csv`.

## Unstated steps

None of these is in `t402.md`, the task row or F426. Effects are in `unstated.csv`: the change in the
exact mean when one step is switched from the reviewed convention.

| Step | Reviewed code | Largest effect |
|---|---|---:|
| Symbol unit | benches are one symbol | -.011 |
| Text types | paragraph lines only | -.008 |
| Apostrophe | word dropped | -.001 |
| Non-gap tags such as `<~>` | halves joined | +.0002 |
| Page names | fRos left out | -.00003 |
| Last window start | never drawn | +.00001 |
| Capital letters | word dropped | 0 |

The first pass matched the code on benches, `<->` as a word break, first alternative reading,
contiguous windows across lines and pages, and pooling both counts from the window.

## Text slips

- `results/t402/t402.md:3` and F426 do not say that only paragraph lines are counted. Only the
  docstring at `scripts/t402_end_lock.py:8` says so.
- `results/t402/t402.md:32` reads "Verdict: see the group rows." and states no verdict. F426 says
  refuted.
