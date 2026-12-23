# supported

T1009 replays T403 (F427). `scripts/t403_dyslexic.py` ran unchanged and reproduced both logged
files byte for byte. Every number in F427's numbers field matches. Full scope, no subset.

## Command

Run once from the worktree root (origin/main at 01a6c2bc; plan at d813a4f5):

```sh
nice -n 10 gtimeout 600 uv run -q --no-project --with numpy python -I -B \
  scripts/t403_dyslexic.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible \
  /private/tmp/claude-501/t1009_work ~/Source/voynich-log/dl results/t1009/run/t403.md \
  > results/t1009/run/run.log 2>&1; echo "exit $?" >> results/t1009/run/run.log
```

| Command | Exit |
|---|---:|
| replay (above) | 0 |
| `cmp results/t1009/run/t403.md results/t403/t403.md` | 0 |
| `cmp results/t1009/run/run.log results/t403/run.log` | 0 |

No wrapper or patched copy was needed. Input hashes are in plan.md.

## Result table

Logged values are from `results/t403/t403.md`. P = one-edit pairs, S/I/D = substitution,
insertion, deletion, W = swapped neighbors, T = swap share.

| Text | Logged P / S / I / D / W / T | Replayed | Match |
|---|---|---|---|
| Voynich ZL A | 6783 / 4094 / 1855 / 780 / 54 / .0080 | 6783 / 4094 / 1855 / 780 / 54 / .0080 | yes |
| Voynich ZL B | 5628 / 3259 / 1574 / 748 / 47 / .0084 | 5628 / 3259 / 1574 / 748 / 47 / .0084 | yes |
| Voynich IT A | 6934 / 4187 / 1890 / 801 / 56 / .0081 | 6934 / 4187 / 1890 / 801 / 56 / .0081 | yes |
| Voynich IT B | 5784 / 3365 / 1618 / 751 / 50 / .0086 | 5784 / 3365 / 1618 / 751 / 50 / .0086 | yes |
| Latin | 1006 / 639 / 193 / 160 / 14 / .0139 | 1006 / 639 / 193 / 160 / 14 / .0139 | yes |
| Latin, errors | 1650 / 869 / 355 / 296 / 130 / .0788 | 1650 / 869 / 355 / 296 / 130 / .0788 | yes |
| Italian | 1004 / 651 / 177 / 164 / 12 / .0120 | 1004 / 651 / 177 / 164 / 12 / .0120 | yes |
| Italian, errors | 1858 / 1019 / 392 / 297 / 150 / .0807 | 1858 / 1019 / 392 / 297 / 150 / .0807 | yes |
| German | 958 / 535 / 242 / 170 / 11 / .0115 | 958 / 535 / 242 / 170 / 11 / .0115 | yes |
| German, errors | 1906 / 966 / 460 / 329 / 151 / .0792 | 1906 / 966 / 460 / 329 / 151 / .0792 | yes |
| Timm generator | 5436 / 3326 / 1431 / 633 / 46 / .0085 | 5436 / 3326 / 1431 / 633 / 46 / .0085 | yes |
| Control; lowest error T; highest plain T | pass; .0788; .0139 | pass; .0788; .0139 | yes |
| Verdict | not dyslexic-like | not dyslexic-like | yes |

## F427

| Claim | Logged | Replayed | Match |
|---|---|---|---|
| Voynich swap share | .0080-.0086 | .0080-.0086 | yes |
| plain swap share (numbers field) | .0115-.0139 | .0115-.0139 | yes |
| plain swap share (finding text) | .012-.014 | .0115-.0139 | rounding slip |
| swap share with errors | .0788-.0807 (.079-.081) | .0788-.0807 | yes |
| Timm swap share | .0085 | .0085 | yes |
| one-edit pairs, Voynich | 5,628-6,934 | 5,628-6,934 | yes |
| one-edit pairs, Bibles | 958-1,006 | 958-1,006 | yes |
| one-edit pairs, Timm | 5,436 | 5,436 | yes |
| Voynich pairs over Bible pairs | "6x" | 5.6-7.1x (ZL) | approximate |
| Voynich T against error T | "a tenth" | .10-.11 | yes |
| errors raise the swap share | 5.7-7x | 5.7-6.9x | yes, rounded |
| mostly substitutions and insertions | "almost all" | 86-88% (ZL), 88% Timm | approximate |

## Disagreements with the text

None is decisive under the rule.

- The finding text gives plain Bibles as .012-.014. German is 11/958 = .01148, so the range is
  .011-.014, as the numbers field (.0115) shows.
- F427's caveat calls the error model "four error kinds in equal shares". The code does not do
  that: a mirror swap on a word with no mirror letter falls back to a transposition
  (`scripts/t402_end_lock.py:48`). Transpositions therefore get more than a quarter of the draws,
  which raises the swap share of the error control. A deletion drawn on a two-letter word also
  does nothing (`scripts/t402_end_lock.py:50`). This is from reading the code; the realized shares
  were not counted.
