# T1090 · Replay of T624

**supported**

T624's scripts, run unchanged with their own seeds, give a `t624.md` byte-identical to
`results/t624/t624.md`. Every number in F697 matches.

| Number | Logged | Replayed | Match |
|---|---:|---:|---|
| Planted detections / 20 | 20 | 20 | yes |
| False flags / 20 | 0 | 0 | yes |
| Small fixture | Pass | Pass | yes |
| ZL cores | 331 | 331 | yes |
| ZL pairs | 1695 | 1695 | yes |
| ZL ties | 312 | 312 | yes |
| ZL reversals | 443 | 443 | yes |
| ZL share | .2614 (F697 .261) | .2614 | yes |
| ZL null mean | .3838 (F697 .384) | .3838 | yes |
| ZL upper p | 1.0000 | 1.0000 | yes |
| ZL lower p | .0002 | .0002 | yes |
| IT2a cores | 334 | 334 | yes |
| IT2a pairs | 1746 | 1746 | yes |
| IT2a ties | 328 | 328 | yes |
| IT2a reversals | 455 | 455 | yes |
| IT2a share | .2606 (F697 .261) | .2606 | yes |
| IT2a null mean | .3788 (F697 .379) | .3788 | yes |
| IT2a upper p | 1.0000 | 1.0000 | yes |
| IT2a lower p | .0002 | .0002 | yes |
| Plant hits under `--mutate=no-plant` | 0, stops before manuscript | 0, stops before manuscript | yes |

No disagreement with the text of `results/t624` or F697.

## Commands

From the worktree root. No subset, no path fix, no script copy. About 6 s for both.

```sh
nice -n 10 gtimeout 600 uv run -q --no-project --with numpy python -I -B scripts/t624_variants.py \
  ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl \
  > results/t1090/replay/t624.md                      # exit 0
# same command with --mutate=no-plant, > results/t1090/replay/mutate.txt 2>&1   # exit 1, expected
cmp results/t624/t624.md results/t1090/replay/t624.md   # exit 0
```

The solver was not used. [Plan and input hashes](plan.md).

## Scope

This reruns the same code on the same data. It is not an independent check of the method.
