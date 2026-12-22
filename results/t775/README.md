# T775 · Do paragraph second lines avoid q beyond what the opener above allows?

**Untestable (exploratory).** The filed test found a halved q share in only 3 of 20 planted
copies on ZL3b and 0 of 20 on IT2a; 16 were needed. Line 2 mostly sits under a gallows,
and a later line in the same paragraph rarely opens on that letter.

Line 2 does open on `q` less often than later lines, 6.1% against 17.6%. Much of that gap
goes with the letter above: under `t`, line 2 and later lines are alike.

![Share of lines opening on q, line 2 and later lines, by the first letter of the line above](t775.svg)

[Every table](t775.md) · [Plan](plan.md)

## ZL3b totals, Currier A and B

| Comparison | Line 2 q | Expected | O/E | 95% interval |
|---|---:|---:|---:|---:|
| class-matched, upper not o, d, s | 35 of 664 | 95.5 | 0.37 | 0.23 to 0.84 |
| the same without `p` and `f` above (seen after scoring) | 16 of 296 | 16.5 | 0.97 | — |
| raw, against all later lines | 43 of 707 | 124.5 | 0.35 | 0.25 to 0.45 |

The plan was committed at bb5e701d before the gate, and the gate at e7488844 before any
line-2 share was computed.

## Limits

- The class-matched 0.37 rests on the later lines under `p` and `f`, 34 lines in all.
- The raw gap mixes the place in the paragraph with the letter above.
- ZL3b and IT2a read the same pages, so IT2a is not a second sample.

## Checks

- A separate parser gives the same units, q counts and expectations.
- The fixture passes, and `--mutate=quppers`, `last`, `strata`, `rate`, `level`, `hits`,
  `mark` and `match` each fail it.
- A second run of the gate and the score wrote identical files.

## Reproduction

From the worktree root:

```sh
scripts/t775_run.sh fixture
scripts/t775_run.sh gate
scripts/t775_run.sh score
scripts/t775_run.sh report
uv run --python python3.14 python scripts/t775_graph.py
```
