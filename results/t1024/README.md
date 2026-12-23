supported

T408 reproduces. The replayed table file is byte-identical to `results/t408/t408.md`, and every number in F432 agrees.
The replay was full. It reruns the same code and does not test the method independently.

## Command

Run from the worktree root (`runs/i627-t1024`), script unchanged, one process, no wrapper or patched copy. Exit code 0.

    gtimeout 1800 nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t408_last_lines_sized.py \
      ~/Source/voynich-research ~/Source/voynich-log/dl/bible \
      /private/tmp/claude-501/t1024_work ~/Source/voynich-log/dl \
      results/t1024/replay/t408.md \
      > results/t1024/replay/run.log 2> results/t1024/replay/err.log

| Check | Result |
|---|---|
| `cmp results/t408/t408.md results/t1024/replay/t408.md` | identical (exit 0) |
| `cmp results/t408/err.log results/t1024/replay/err.log` | identical (exit 0) |
| `diff results/t408/run.log results/t1024/replay/run.log` | exit 1: only the logged final line `exit 0` is absent |

The extra `exit 0` line in the old `run.log` is not printed by the script.

## Findings row F432

| Number (F432) | Logged | Replayed | Match |
|---|---:|---:|---|
| ZL A, last JS | .378 | .378 | yes |
| ZL A, last null | .365 | .3645130243 | yes |
| ZL A, last p | .036 | .036 | yes |
| ZL A, first p | .002 | .002 | yes |
| ZL B, last JS | .268 | .268 | yes |
| ZL B, last null | .255 | .255 | yes |
| ZL B, last p | .002 | .002 | yes |
| ZL B, first p | .002 | .002 | yes |
| IT A, last JS | .371 | .371 | yes |
| IT A, last null | .371 | .371 | yes |
| IT A, last p | .485 | .485 | yes |
| IT A, first p | .002 | .002 | yes |
| IT B, last JS | .270 | .270 | yes |
| IT B, last null | .262 | .262 | yes |
| IT B, last p | .030 | .030 | yes |
| IT B, first p | .002 | .002 | yes |
| ZL A, first JS | .491 | .491 | yes |
| ZL A, first null | .365 | .365 | yes |
| Latin poured, last p | .940 | .940 | yes |
| planted register, last p | .002 | .002 | yes |

## Every table cell and call

| Number (logged in t408.md) | Logged | Replayed | Match |
|---|---:|---:|---|
| Latin in the Voynich's lines, Paragraphs | 600 | 600 | yes |
| Latin in the Voynich's lines, last JS | 0.3170 | 0.3170 | yes |
| Latin in the Voynich's lines, last null | 0.3234 | 0.3234 | yes |
| Latin in the Voynich's lines, last p | 0.940 | 0.940 | yes |
| Latin in the Voynich's lines, first JS | 0.3298 | 0.3298 | yes |
| Latin in the Voynich's lines, first null | 0.3233 | 0.3233 | yes |
| Latin in the Voynich's lines, first p | 0.072 | 0.072 | yes |
| Latin, closing register planted in last lines, Paragraphs | 600 | 600 | yes |
| Latin, closing register planted in last lines, last JS | 0.4044 | 0.4044 | yes |
| Latin, closing register planted in last lines, last null | 0.3383 | 0.3383 | yes |
| Latin, closing register planted in last lines, last p | 0.002 | 0.002 | yes |
| Latin, closing register planted in last lines, first JS | 0.3468 | 0.3468 | yes |
| Latin, closing register planted in last lines, first null | 0.3379 | 0.3379 | yes |
| Latin, closing register planted in last lines, first p | 0.018 | 0.018 | yes |
| Voynich ZL A, Paragraphs | 197 | 197 | yes |
| Voynich ZL A, last JS | 0.3784 | 0.3784 | yes |
| Voynich ZL A, last null | 0.3645 | 0.3645 | yes |
| Voynich ZL A, last p | 0.036 | 0.036 | yes |
| Voynich ZL A, first JS | 0.4908 | 0.4908 | yes |
| Voynich ZL A, first null | 0.3654 | 0.3654 | yes |
| Voynich ZL A, first p | 0.002 | 0.002 | yes |
| Voynich ZL B, Paragraphs | 403 | 403 | yes |
| Voynich ZL B, last JS | 0.2680 | 0.2680 | yes |
| Voynich ZL B, last null | 0.2548 | 0.2548 | yes |
| Voynich ZL B, last p | 0.002 | 0.002 | yes |
| Voynich ZL B, first JS | 0.3392 | 0.3392 | yes |
| Voynich ZL B, first null | 0.2545 | 0.2545 | yes |
| Voynich ZL B, first p | 0.002 | 0.002 | yes |
| Voynich IT A, Paragraphs | 207 | 207 | yes |
| Voynich IT A, last JS | 0.3710 | 0.3710 | yes |
| Voynich IT A, last null | 0.3710 | 0.3710 | yes |
| Voynich IT A, last p | 0.485 | 0.485 | yes |
| Voynich IT A, first JS | 0.4880 | 0.4880 | yes |
| Voynich IT A, first null | 0.3710 | 0.3710 | yes |
| Voynich IT A, first p | 0.002 | 0.002 | yes |
| Voynich IT B, Paragraphs | 400 | 400 | yes |
| Voynich IT B, last JS | 0.2702 | 0.2702 | yes |
| Voynich IT B, last null | 0.2620 | 0.2620 | yes |
| Voynich IT B, last p | 0.030 | 0.030 | yes |
| Voynich IT B, first JS | 0.3526 | 0.3526 | yes |
| Voynich IT B, first null | 0.2621 | 0.2621 | yes |
| Voynich IT B, first p | 0.002 | 0.002 | yes |
| Controls call | pass. | pass. | yes |
| A call | undecided. | undecided. | yes |
| B call | undecided. | undecided. | yes |

## Text that disagrees

The T1024 row in `tasks.csv` (and the issue) describes F432 as "a closing register in paragraph-last lines".
F432 and `t408.md` say the opposite: status undecided in A and B, and "there is no matching closing register".
The replay supports that the numbers reproduce, not that a closing register exists.

## Extra digits

The table prints the ZL A last-line null as 0.3645, which cannot be rounded to F432's three places either way.
`scripts/t1024_t408_last_lines_sized.py` is a sed copy that changes one format field (`{ln_:.4f}` to `{ln_:.10f}`).
Rerun with the same arguments and output `results/t1024/replay/t408_digits.md` (exit code 0), it gives 0.3645130243, so .365 is right.
