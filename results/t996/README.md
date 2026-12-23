# T996: replay of T409

**supported.** T409 reproduces on a replay of its own script. t409.md, run.log and err.log are
byte-identical to the files in results/t409/.

## Compared numbers

Every number in results/t409/t409.md is covered by the byte comparison. The table lists those in row F433.

| Number | Logged | Replayed | Match |
|---|---|---|---|
| Label words, ZL / IT2a | 1,072 / 945 | 1072 / 945 | yes |
| Label closer share, ZL / IT2a | .924 / .924 | .924 / .924 | yes |
| Label closer share, headline | 92.4% | .924 in both | yes |
| Matched text share, ZL / IT2a | .940 / .943 | .940 / .943 | yes |
| 99% interval, ZL | .921-.957 | .921-.957 | yes |
| 99% interval, IT2a | .923-.962 | .923-.962 | yes |
| Labels starting with o, ZL / IT2a | 57% / 55% | .57 / .55 | yes |
| Matched text starting with o, ZL / IT2a | 35% / 31% | .35 / .31 | yes |
| -y, label vs text, ZL ; IT2a | more | .43 vs .37 ; .41 vs .40 | yes |
| -m, label vs text, both | more | .06 vs .02 | yes |
| -n, label vs text, both | .08 vs .13 | .08 vs .13 | yes |
| Draws | 2000 | 2000 | yes |
| Call, ZL / IT2a / verdict | as text | as text / as text / as text | yes |

Numbers that F433's notes cite from T840 and T904 (145 fRos words, the restored-label call) belong to
those tasks and were not replayed. This replay does not test T904's correction to the call.

## Command

As in [plan.md](plan.md), run from the worktree root. Exit code 0.

```sh
V=~/Source/voynich-log
nice -n 10 gtimeout 600 uv run -q --no-project --with numpy python -I -B scripts/t409_label_closers.py \
  ~/Source/voynich-research $V/dl/bible /private/tmp/claude-501/t996 $V/dl results/t996/replay/t409.md \
  > results/t996/replay/run.log 2> results/t996/replay/err.log
echo "exit $?" >> results/t996/replay/run.log
```

`cmp results/t409/$f results/t996/replay/$f` exited 0 for all three files.

| File | SHA-256, logged and replayed |
|---|---|
| t409.md | 00c2da8640f5c447b12d4fb11a37ee704607bae8bf138ca9ebc3f4f47feb4f33 |
| run.log | 79b1612339342cc45c074c1fca452926bd3a2ef59cfa86c3c28678049446a706 |
| err.log | e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 |

No old script was changed or copied. No path fix or worker limit was needed. Input hashes are in plan.md.

## Disagreements

None.
