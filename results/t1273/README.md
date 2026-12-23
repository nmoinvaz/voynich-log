# T1273: recount of T791

**Verdict: refuted**, on the gate only. Every score number reproduces, and so does T791's own verdict. 73 of 75 deciding values match.

## Failing values

| Value | T791 | Recount | Tolerance |
|---|---:|---:|---:|
| gate, +8 plant, calls by C of 200 (`t791.md:9`) | 133 | 156 | 17.6 |
| gate, independent word clustering, A and B (`t791.md:11`) | 5 | 1 | 3.0 |

**The first is a defect in T791.** `plan.md:12` says the none and plant arms shuffle the classes within stratification A. `scripts/t791_shapes.py:150` reads the classes in stratum order and writes them back in unit order. A unit can then get the class of another stratum, mostly on the same page. It is a stated step, so the recount follows the plan.

Run after the results (exploratory, `diag_lexsort.json`), the same move reproduces T791's counts:

| Gate value | T791 | Within A, as planned | As coded |
|---|---:|---:|---:|
| plant, C of 200 | 133 | 156 | 133 |
| plant, A and B of 200 | 171 | 162 | 182 |
| plant, all three of 200 | 127 | 138 | 126 |
| plant, A of 1,000 (`linec.txt`) | 906 | 856 | 909 |
| plant, C of 1,000 (`plan.md:39`) | 652 | 792 | 659 |

The gate passes either way, so T791's verdict stands.

**The second is a tolerance set too tight.** It is still reported as failing and the tolerance was not changed. At a count of 1 the estimated standard error is about 1. Over 2,000 runs (exploratory) the arm is called in 41, which is 4.1 per 200 and agrees with T791's 5.

## What reproduces

| Value | T791 | Recount |
|---|---:|---:|
| sh words / ch words | 4,001 / 8,748 | 4,001 / 8,748 |
| sh against ch, points | +10.5 | +10.5 |
| shapes 2, 3, 5, rare, points | 9.9, 13.4, 13.5, 6.9 | the same |
| statistic A, B, C | 3.728, 3.951, 5.983 | the same |
| p A | .295 | .287 |
| p B | .277 | .270 |
| p C | .114 | .112 |

All other gate counts and all eight gate bars match. `checks.csv` has every value. Rows marked not deciding cover the first gate and the line counts in `plan.md`. Six fail there: two first-gate counts, the three plant line counts (the same defect), and the tied-line C count (16 in `plan.md:39` against 4; T791's own gate has 7).

## Blind first pass

`blind_score.json` and `blind_gate.json` were pushed before any T791 code was read. They give 3,929 sh words, 8,565 ch words, a gap of +10.3 and p of .27, .30 and .15 for A, B and C. The gap from T791 comes from one unstated step: whether the next word must be readable. Under the reviewed code's convention the counts are exact.

## Unstated steps

See `unstated.csv`.

## Departures from the plan

- The `reviewed` conventions were added to the script after the blind pass, as the issue provides.
- The `lexsort` and `diag` options were added after the results. They are exploratory. A first try, a shuffle within the page, gave 137 for C and was dropped for the exact move; its output is not kept.
- The plan's independence note stands: the ledger search printed row F1279, and file names in `results/t791/` were listed.

## Text slips

- `results/t791/README.md:20-22` and `t791.md:3`: "Informative words" 2,439, 2,389 and 1,378 count strata holding shape `2` and another, including strata where q never varies. The words that inform the statistic are 1,946, 2,168 and 732.
- `README.md:3` and `findings.csv:890` (F889): "the six shapes ... do not differ". Four classes were tested, with `%`, `+`, `!` pooled. v101 also has `#`, which the T442b table reads as `sh` but leaves unmapped (34 glyphs in paragraph lines).
- `t791.md:3`: 8,748 ch words. One more, at f115r.13, is lost because `t791_shapes.py:45` does not strip the hand tag `<@H=3>`.
- `plan.md:9`: "with a next word on the line" does not say that the next word may be unreadable.
- `README.md:45`: the "49% to 64%" check has no script or design. A plant on shape `3` alone here is found by A in 54%, B in 67% and C in 44% of 1,000 runs.
- `README.md:51-63`: no command for `linec.txt`, and `t791_linec.py` draws from an unstated seed.

## Runs

From the worktree root, one process under `nice -n 10`, `python3.14 -I -B`, standard library only. All exit 0.

```sh
scripts/t1273_recount.py score OUT.json              # blind_score.json
scripts/t1273_recount.py gate OUT.json               # blind_gate.json
scripts/t1273_recount.py score OUT.json reviewed     # score.json
scripts/t1273_recount.py gate OUT.json reviewed      # gate.json
scripts/t1273_recount.py diag OUT.json reviewed lexsort # diag_lexsort.json
scripts/t1273_compare.py score.json gate.json checks.csv
```

The blind and reviewed score and gate runs and the comparison were each run twice and compared with `cmp`. All were identical. `diag` ran once.
