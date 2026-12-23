# T995: replay of T407

**Supported.** T407's numbers reproduce exactly. `t407.md` and `err.log` are byte-identical to the logged files.

`run.log` differs in one line only. The logged file ends with `exit 0` (results/t407/run.log:17), which the script does not print. It was appended at the original run.

No number or claim disagrees.

## Findings row F431 (findings.csv:432)

| Number | Logged | Replayed | Match |
|---|---:|---:|---|
| ZL same line obs/exp | 1.158 | 1.158 | yes |
| ZL across a break obs/exp | 1.131 | 1.131 | yes |
| ZL D | +.024 | +.024 | yes |
| ZL CI | -.025 to +.070 | -.025 to +.070 | yes |
| IT2a D | +.019 | +.019 | yes |
| IT2a CI | -.033 to +.075 | -.033 to +.075 | yes |
| Latin D | -.089 | -.089 | yes |
| Latin CI | -.187 to +.020 | -.187 to +.020 | yes |
| Planted D | +1.105 | +1.105 | yes |
| Planted lower CI | +1.017 | +1.017 | yes |

The row's claims also hold on the replayed numbers: Latin CI includes 0, planted lower CI > .10, and both A and B CIs include 0 in ZL and IT2a.
The pointer to F050 (the glyph junction stops at the line break) was not replayed. It is not a T407 number.

## results/t407/t407.md

| Text | Number | Logged | Replayed | Match |
|---|---|---:|---:|---|
| Latin in the Voynich's lines | Paragraphs | 711 | 711 | yes |
| Latin in the Voynich's lines | Same line obs/exp | 0.923 | 0.923 | yes |
| Latin in the Voynich's lines | Across a break obs/exp | 1.009 | 1.009 | yes |
| Latin in the Voynich's lines | D | -0.089 | -0.089 | yes |
| Latin in the Voynich's lines | 95% CI | -0.187 to +0.020 | -0.187 to +0.020 | yes |
| Latin, same-line copies planted | Paragraphs | 711 | 711 | yes |
| Latin, same-line copies planted | Same line obs/exp | 2.190 | 2.190 | yes |
| Latin, same-line copies planted | Across a break obs/exp | 0.725 | 0.725 | yes |
| Latin, same-line copies planted | D | +1.105 | +1.105 | yes |
| Latin, same-line copies planted | 95% CI | +1.017 to +1.197 | +1.017 to +1.197 | yes |
| Voynich ZL A+B | Paragraphs | 711 | 711 | yes |
| Voynich ZL A+B | Same line obs/exp | 1.158 | 1.158 | yes |
| Voynich ZL A+B | Across a break obs/exp | 1.131 | 1.131 | yes |
| Voynich ZL A+B | D | +0.024 | +0.024 | yes |
| Voynich ZL A+B | 95% CI | -0.025 to +0.070 | -0.025 to +0.070 | yes |
| Voynich ZL A | Paragraphs | 234 | 234 | yes |
| Voynich ZL A | Same line obs/exp | 1.151 | 1.151 | yes |
| Voynich ZL A | Across a break obs/exp | 1.148 | 1.148 | yes |
| Voynich ZL A | D | +0.003 | +0.003 | yes |
| Voynich ZL A | 95% CI | -0.092 to +0.101 | -0.092 to +0.101 | yes |
| Voynich ZL B | Paragraphs | 477 | 477 | yes |
| Voynich ZL B | Same line obs/exp | 1.153 | 1.153 | yes |
| Voynich ZL B | Across a break obs/exp | 1.127 | 1.127 | yes |
| Voynich ZL B | D | +0.023 | +0.023 | yes |
| Voynich ZL B | 95% CI | -0.049 to +0.092 | -0.049 to +0.092 | yes |
| Voynich IT A+B | Paragraphs | 717 | 717 | yes |
| Voynich IT A+B | Same line obs/exp | 1.149 | 1.149 | yes |
| Voynich IT A+B | Across a break obs/exp | 1.127 | 1.127 | yes |
| Voynich IT A+B | D | +0.019 | +0.019 | yes |
| Voynich IT A+B | 95% CI | -0.033 to +0.075 | -0.033 to +0.075 | yes |
| Voynich IT A | Paragraphs | 239 | 239 | yes |
| Voynich IT A | Same line obs/exp | 1.169 | 1.169 | yes |
| Voynich IT A | Across a break obs/exp | 1.129 | 1.129 | yes |
| Voynich IT A | D | +0.035 | +0.035 | yes |
| Voynich IT A | 95% CI | -0.064 to +0.128 | -0.064 to +0.128 | yes |
| Voynich IT B | Paragraphs | 478 | 478 | yes |
| Voynich IT B | Same line obs/exp | 1.147 | 1.147 | yes |
| Voynich IT B | Across a break obs/exp | 1.118 | 1.118 | yes |
| Voynich IT B | D | +0.026 | +0.026 | yes |
| Voynich IT B | 95% CI | -0.038 to +0.094 | -0.038 to +0.094 | yes |
| All | Controls and verdict | Controls: pass. Verdict: not vocabulary units. | Controls: pass. Verdict: not vocabulary units. | yes |

## Commands

From the worktree root at origin/main 63961671, plan committed first at 15f53621.

```sh
nice -n 10 gtimeout 900 uv run -q --no-project --with numpy python -I -B scripts/t407_line_unit.py \
  ~/Source/voynich-research ~/Source/voynich-log/dl/bible <scratch dir> ~/Source/voynich-log/dl \
  results/t995/run/t407.md > results/t995/run/run.log 2> results/t995/run/err.log
```

| Command | Exit | Result |
|---|---:|---|
| replay above (39 s, Python 3.14.7) | 0 | 8 texts |
| `cmp results/t407/t407.md results/t995/run/t407.md` | 0 | identical |
| `cmp results/t407/err.log results/t995/run/err.log` | 0 | identical |
| `cmp results/t407/run.log results/t995/run/run.log` | 1 | only the trailing `exit 0` |

The script was run unchanged, with no wrapper or patched copy. The script and the local modules it imports have no commit after a84fb60c. Input hashes are in plan.md. Scope was the full run.
