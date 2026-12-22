supported

# T987: replay of T348

All three rerun outputs are byte-identical to the committed files (`cmp`).
Every number in `results/t348_ZL3b-n.md`, `results/t348_IT2a-n.md` and F350 reproduces.
Scope: the full T348 replay, no subset. No script was changed or copied.

The verdict covers reproduction only. F350 itself stays refuted: its block-start rule
rests on a null that let words match themselves (F353).

## Compared numbers

Each entry is O/E / z.

| Number (source) | Logged | Replayed | Match |
|---|---|---|---|
| ZL line openings (F350) | .41 / -16.7 | 0.41 / -16.7 | yes |
| ZL post-gap openings (F350) | .60 / -5.5 | 0.60 / -5.5 | yes |
| ZL post-gap halves (F350) | .50 / -4.8, .70 / -2.9 | 0.50 / -4.8, 0.70 / -2.9 | yes |
| ZL word straight above (F350) | 1.11 / +7.0, n 19,984 | 1.11 / 7.0, n 19984 | yes |
| ZL same word index (F350) | 1.06 / +4.0 | 1.06 / 4.0 | yes |
| ZL half-line shift (F350) | 1.02 / +1.3 | 1.02 / 1.3 | yes |
| IT2a O/E: openings, post-gap, above, index, shift (F350) | .40, .61, 1.11, 1.07, 1.01 | 0.40, 0.61, 1.11, 1.07, 1.01 | yes |
| Control, openings <= .5 and z <= -5 in both halves (F350) | pass in both | ZL .37 / -12.3, .46 / -11.2; IT2a .37 / -12.6, .43 / -11.6 | yes |
| Shifted reference (F350) | 1.01-1.02 | 1.02, 1.01 | yes |
| Clean post-gap, ZL (F350 correction, from T357) | .88 / -1.6 | 0.88 / -1.6 | yes |
| T348 rule on clean numbers (F350 correction) | control-failed | control-failed | yes |
| `t348_ZL3b-n.md`, all cells and verdict | block-specific | byte-identical | yes |
| `t348_IT2a-n.md`, all cells and verdict | block-specific | byte-identical | yes |
| `t357_ZL3b-n.md` (extra, declared) | committed file | byte-identical | yes |

## Commands

From the worktree root, `nice -n 10`, one process each, `timeout 1800`.

```sh
R=~/Source/voynich-research; D=~/Source/voynich-log/dl; W=<scratch>
py() { nice -n 10 timeout 1800 uv run -q --no-project --with numpy python -I -B "$@"; }
py scripts/t348_vertical_avoid.py $R $D/bible $W $D voynich_20261028/data/ZL3b-n.txt results/t987/t348_ZL3b-n.md
py scripts/t348_vertical_avoid.py $R $D/bible $W $D voynich_20261028/data/IT2a-n.txt results/t987/t348_IT2a-n.md
py scripts/t357_null_audit.py $R $D/bible $W $D voynich_20261028/data/ZL3b-n.txt results/t987/t357_ZL3b-n.md
```

| Run | Exit | Time (s) |
|---|---:|---:|
| T348 ZL3b | 0 | 54 |
| T348 IT2a | 0 | 86 |
| T357 ZL3b | 0 | 370 |

Input SHA-256:

- ZL3b-n.txt `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`
- IT2a-n.txt `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5`

## Disagreements with the text

None in the numbers.
