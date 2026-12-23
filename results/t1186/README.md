# T1186 · Replay of T789

[Issue 789](https://github.com/nmoinvaz/voynich-log/issues/789) · [Plan](plan.md) · [Every value](compare.csv) ·
[Replay outputs](replay/)

**Supported.** T789's script reproduces its numbers exactly. All six JSON files and `tables.md` are
byte-identical to `results/t789/`, and all 1,590 values in them match. F880's numbers follow from
them. The whole scope ran; no subset. No old script was changed.

## Shared-token excess, T789 and replay

| Set | Reading | Pairs | Observed | Matched | Excess T789 | Excess replay | p T789 | p replay | Alpha | Plant / 20 | False / 20 | Gate |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| a | ZL3b | 14 | .18887 | .16063 | +.02824 | +.02824 | .04340 | .04340 | .0125 | 20 | 1 | pass |
| a | IT2a | 14 | .18746 | .15470 | +.03276 | +.03276 | .02460 | .02460 | .05 | 20 | 4 | fail |
| b | ZL3b | 13 | .18024 | .15739 | +.02284 | +.02284 | .08829 | .08829 | .0125 | 20 | 1 | pass |
| b | IT2a | 13 | .17737 | .15175 | +.02562 | +.02562 | .06419 | .06419 | .05 | 20 | 3 | fail |
| c | ZL3b | 12 | .16952 | .15500 | +.01452 | +.01452 | .19998 | .19998 | .0125 | 18 | 0 | pass |
| c | IT2a | 12 | .16603 | .14946 | +.01656 | +.01656 | .16628 | .16628 | .05 | 20 | 2 | pass |

Observed, matched, alpha, plant, false and gate are the same in both runs.

## F880 and T789's README

| Claim | Logged | Replay |
|---|---|---|
| ZL excess, sets a, b, c | +.028, +.023, +.015 | +.02824, +.02284, +.01452 |
| ZL p, sets a, b, c | .043, .088, .20 | .04340, .08829, .19998 |
| IT2a excess, sets a, b, c | +.033, +.026, +.017 | +.03276, +.02562, +.01656 |
| IT2a p, sets a, b, c | .025, .064, .166 | .02460, .06419, .16628 |
| Scored pairs, sets a, b, c | 14, 13, 12 | 14, 13, 12 |
| IT2a gate, sets a, b, c | fail, fail, pass | fail, fail, pass |
| ZL gate, sets a, b, c | pass, pass, pass | pass, pass, pass |
| IT2a random sets called, a and b (limit 2) | 4, 3 | 4, 3 |
| Share of the excess left in set c | about half | ZL 51%, IT2a 51% |
| Matched control mean, ZL, sets a, b, c | falls | .16063, .15739, .15500 |
| T782 gates and token blocks reproduced | exactly | the script's check passed |
| `pair` fault stops | yes | yes, `ValueError: archived pairs` |
| `archive` fault stops | yes | yes, `ValueError: ZL3b baseline` |

## Commands and exit codes

From the worktree root, with `REPO=$HOME/Source/voynich-research` and
`DATA=$HOME/Source/voynich-log/dl`:

| Command | Exit | Wall time |
|---|---:|---:|
| `nice -n 10 python3.14 -I -B scripts/t1186_run.py "$REPO" "$DATA/bible" scripts "$DATA"` | 0 | 32 s |
| the same with `pair` appended | 1, as required | under 1 s |
| the same with `archive` appended | 1, as required | 6 s |
| `python3.14 -I -B scripts/t1186_compare.py` | 0 | |

## Scripts added

- `scripts/t1186_run.py`: imports `t789_pairs.py` unchanged and moves its output folder to `replay/`.
- `scripts/t1186_compare.py`: writes `compare.csv` and checks the bytes.

## Notes

- The script calls no solver and no drift code. No seed-order or platform difference appeared.
- No output is over 100 kB, so the files are committed and there is no `texts.sha256`.
- T822 had already rerun T789 on the original ZL3b (`results/t822/V0/t789/`), though the issue says
  no replay is in the ledger.
- The replay shows the numbers are repeatable. It does not test the pair sets, which were chosen
  after T782 and T783 were seen.
