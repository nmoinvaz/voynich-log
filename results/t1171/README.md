# T1171: replay of T715

Supported. Both replayed files, `tables.md` and `t715.svg`, are byte-identical to
`results/t715/`. No replayed file differs.

One text slip in findings row F807, for the coordinator to rule on. It writes the
paragraph-final core excess as +.43 for both A and B. The values are +.424588 and
+.424908, which round to +.42. T715's README prints +.425, so this looks like
rounding twice. It is treated as a slip, not a failed replay, because the computed
output is identical. The plan listed F807's numbers as decisive, so a strict reading
of that line would give refuted.

| Value | Logged | Replayed |
|---|---|---|
| A core | findings.csv:808, +.43 | results/t1171/replay/tables.md:10, +0.424588 |
| B core | findings.csv:808, +.43 | results/t1171/replay/tables.md:34, +0.424908 |

F807's "2%" share for y- or t-initial openers is the ZL3b value (1.90%). IT2a gives
11.35% and GC2a 4.55%. The row says "in all three readings" about the closing unit,
not about this share.

## Commands

From the worktree root, one process at nice -n 10. Plan committed at 241836de first.

```sh
run_parts() {
    nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t715_parts.py \
        ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl "$@"
}
```

| Command | Exit | Seconds | Result |
|---|---:|---:|---|
| `run_parts fixture` | 0 | 0 | toy checks pass |
| `run_parts score > results/t1171/replay/tables.md` | 0 | 25 | identical to results/t715/tables.md |
| `run_parts control` | 0 | 28 | T667 and T704 reproduced |
| `run_parts fixture --mutate=suffix` | 1 | 1 | rejected, "suffix fixture" |
| `run_parts fixture --mutate=donor` | 1 | 0 | rejected, "own-line donor" |
| `run_parts fixture --mutate=page` | 1 | 0 | rejected, "page weighting" |
| `run_parts control --mutate=sample` | 1 | 31 | rejected, "ZL3b-A Final word lengths" |
| `python -I -B scripts/t1171_t715_graph.py` | 0 | 0 | identical to results/t715/t715.svg |
| `python -I -B scripts/t1171_check.py > results/t1171/compare.md` | 0 | 0 | 125 entries, 2 do not match |

The graph and check commands use the same `uv run` prefix.

`scripts/t1171_t715_graph.py` is `scripts/t715_graph.py` with the output folder
changed to `results/t1171/replay`. No worker wrapper was needed. NumPy was 2.5.5;
the original used 2.5.4.

## Compared numbers

Every number in the old tables and figure is covered by the byte comparison. The
table below covers the numbers written in `results/t715/README.md` and F807.
`results/t715/plan.md` states no measured values.

| Where | What | Logged | Replayed | Match |
|---|---|---:|---:|---|
| README:21 | ZL3b-A Final lines | 137 | 137 | yes |
| README:21 | ZL3b-A Final total | +.734 | +0.734183 | yes |
| README:21 | ZL3b-A Final Core excess | +.425 | +0.424588 | yes |
| README:21 | ZL3b-A Final Core low | .165 | +0.165366 | yes |
| README:21 | ZL3b-A Final Core high | .670 | +0.669683 | yes |
| README:21 | ZL3b-A Final Closer excess | +.310 | +0.309595 | yes |
| README:21 | ZL3b-A Final Closer low | .086 | +0.085530 | yes |
| README:21 | ZL3b-A Final Closer high | .534 | +0.533779 | yes |
| README:21 | ZL3b-A Final Core share | 57.83% | 57.83% | yes |
| README:21 | ZL3b-A Final carrying part | Core | yes | yes |
| README:22 | ZL3b-A First lines | 813 | 813 | yes |
| README:22 | ZL3b-A First total | +.287 | +0.286580 | yes |
| README:22 | ZL3b-A First Core excess | +.136 | +0.135746 | yes |
| README:22 | ZL3b-A First Core low | .028 | +0.027969 | yes |
| README:22 | ZL3b-A First Core high | .257 | +0.257007 | yes |
| README:22 | ZL3b-A First Closer excess | +.151 | +0.150834 | yes |
| README:22 | ZL3b-A First Closer low | .060 | +0.059580 | yes |
| README:22 | ZL3b-A First Closer high | .235 | +0.234860 | yes |
| README:22 | ZL3b-A First Closer share | 52.63% | 52.63% | yes |
| README:22 | ZL3b-A First carrying part | Closer | yes | yes |
| README:23 | ZL3b-B Final lines | 420 | 420 | yes |
| README:23 | ZL3b-B Final total | +.429 | +0.428573 | yes |
| README:23 | ZL3b-B Final Core excess | +.425 | +0.424908 | yes |
| README:23 | ZL3b-B Final Core low | .258 | +0.258481 | yes |
| README:23 | ZL3b-B Final Core high | .586 | +0.585548 | yes |
| README:23 | ZL3b-B Final Closer excess | +.004 | +0.003665 | yes |
| README:23 | ZL3b-B Final Closer low | −.107 | -0.106918 | yes |
| README:23 | ZL3b-B Final Closer high | .110 | +0.109664 | yes |
| README:23 | ZL3b-B Final Core share | 99.14% | 99.14% | yes |
| README:23 | ZL3b-B Final carrying part | Core | yes | yes |
| README:24 | ZL3b-B First lines | 1,414 | 1414 | yes |
| README:24 | ZL3b-B First total | +.239 | +0.238633 | yes |
| README:24 | ZL3b-B First Core excess | −.003 | -0.003103 | yes |
| README:24 | ZL3b-B First Core low | −.126 | -0.125714 | yes |
| README:24 | ZL3b-B First Core high | .115 | +0.114998 | yes |
| README:24 | ZL3b-B First Closer excess | +.242 | +0.241736 | yes |
| README:24 | ZL3b-B First Closer low | .158 | +0.157915 | yes |
| README:24 | ZL3b-B First Closer high | .329 | +0.329256 | yes |
| README:24 | ZL3b-B First Closer share | 101.30% | 101.30% | yes |
| README:24 | ZL3b-B First carrying part | Closer | yes | yes |
| README:41 | ZL3b A start closing share | 52.63% | 52.63% | yes |
| README:41 | ZL3b B start closing share | 101.30% | 101.30% | yes |
| README:41 | ZL3b B start one-glyph ending | −.024 | -0.024056 | yes |
| README:42 | IT2a A start closing share | 42.64% | 42.64% | yes |
| README:42 | IT2a B start closing share | 100.08% | 100.08% | yes |
| README:42 | IT2a B start one-glyph ending | −.019 | -0.019150 | yes |
| README:43 | GC2a A start closing share | 30.15% | 30.15% | yes |
| README:43 | GC2a B start closing share | 79.49% | 79.49% | yes |
| README:43 | GC2a B start one-glyph ending | −.046 | -0.046480 | yes |
| README:60 | ZL3b-A Final y/t frequency | 4.38% | 4.38% | yes |
| README:60 | ZL3b-A Final y/t mean | +1.240 | +1.240079 | yes |
| README:60 | ZL3b-A Final other mean | +.711 | +0.711013 | yes |
| README:60 | ZL3b-A Final y/t share | 7.40% | 7.40% | yes |
| README:60 | ZL3b-A Final other share | 92.60% | 92.60% | yes |
| README:61 | ZL3b-A First y/t frequency | 15.50% | 15.50% | yes |
| README:61 | ZL3b-A First y/t mean | +.306 | +0.306488 | yes |
| README:61 | ZL3b-A First other mean | +.283 | +0.282929 | yes |
| README:61 | ZL3b-A First y/t share | 16.57% | 16.57% | yes |
| README:61 | ZL3b-A First other share | 83.43% | 83.43% | yes |
| README:62 | ZL3b-B Final y/t frequency | 2.62% | 2.62% | yes |
| README:62 | ZL3b-B Final y/t mean | +.176 | +0.176010 | yes |
| README:62 | ZL3b-B Final other mean | +.435 | +0.435366 | yes |
| README:62 | ZL3b-B Final y/t share | 1.08% | 1.08% | yes |
| README:62 | ZL3b-B Final other share | 98.92% | 98.92% | yes |
| README:63 | ZL3b-B First y/t frequency | 17.11% | 17.11% | yes |
| README:63 | ZL3b-B First y/t mean | +.026 | +0.026427 | yes |
| README:63 | ZL3b-B First other mean | +.282 | +0.282450 | yes |
| README:63 | ZL3b-B First y/t share | 1.90% | 1.90% | yes |
| README:63 | ZL3b-B First other share | 98.10% | 98.10% | yes |
| README:75 | ZL3b-A Final matched | 70 | 70 | yes |
| README:75 | ZL3b-A Final all | 137 | 137 | yes |
| README:75 | ZL3b-A Final same-line excess | +1.068 | +1.068228 | yes |
| README:75 | ZL3b-A Final matched excess | +.230 | +0.230260 | yes |
| README:75 | ZL3b-A Final matched low | .019 | +0.018800 | yes |
| README:75 | ZL3b-A Final matched high | .451 | +0.451130 | yes |
| README:75 | ZL3b-A Final remaining | 21.56% | 21.56% | yes |
| README:76 | ZL3b-A First matched | 516 | 516 | yes |
| README:76 | ZL3b-A First all | 813 | 813 | yes |
| README:76 | ZL3b-A First same-line excess | +.685 | +0.685023 | yes |
| README:76 | ZL3b-A First matched excess | +.273 | +0.272722 | yes |
| README:76 | ZL3b-A First matched low | .182 | +0.182069 | yes |
| README:76 | ZL3b-A First matched high | .357 | +0.356523 | yes |
| README:76 | ZL3b-A First remaining | 39.81% | 39.81% | yes |
| README:77 | ZL3b-B Final matched | 333 | 333 | yes |
| README:77 | ZL3b-B Final all | 420 | 420 | yes |
| README:77 | ZL3b-B Final same-line excess | +.372 | +0.372231 | yes |
| README:77 | ZL3b-B Final matched excess | −.024 | -0.023794 | yes |
| README:77 | ZL3b-B Final matched low | −.130 | -0.129849 | yes |
| README:77 | ZL3b-B Final matched high | .077 | +0.076823 | yes |
| README:77 | ZL3b-B Final remaining | −6.39% | -6.39% | yes |
| README:78 | ZL3b-B First matched | 870 | 870 | yes |
| README:78 | ZL3b-B First all | 1,414 | 1414 | yes |
| README:78 | ZL3b-B First same-line excess | +.744 | +0.743836 | yes |
| README:78 | ZL3b-B First matched excess | +.207 | +0.207028 | yes |
| README:78 | ZL3b-B First matched low | .140 | +0.140285 | yes |
| README:78 | ZL3b-B First matched high | .281 | +0.280755 | yes |
| README:78 | ZL3b-B First remaining | 27.83% | 27.83% | yes |
| README:46 | GC2a-B Final Long total | +.016 | +0.015943 | yes |
| README:46 | GC2a-B Final Long total | −.139 | -0.138821 | yes |
| README:46 | GC2a-B Final Long total | .170 | +0.170499 | yes |
| findings.csv F807 | ZL3b-A Final Core | +.43 | +0.424588 | NO |
| findings.csv F807 | ZL3b-A Final Total | +.73 | +0.734183 | yes |
| findings.csv F807 | ZL3b-B Final Core | +.43 | +0.424908 | NO |
| findings.csv F807 | ZL3b-B Final Total | +.43 | +0.428573 | yes |
| findings.csv F807 | ZL3b-B First Closer | +.24 | +0.241736 | yes |
| findings.csv F807 | ZL3b-B First Total | +.24 | +0.238633 | yes |
| findings.csv F807 | ZL3b-A First Core | +.14 | +0.135746 | yes |
| findings.csv F807 | ZL3b-A First Closer | +.15 | +0.150834 | yes |
| findings.csv F807 | ZL3b-B start one-glyph ending | -.02 | -0.024056 | yes |
| findings.csv F807 | ZL3b-B First y/t share | 2% | 1.90% | yes |
| findings.csv F807 | ZL3b-A First y/t share | 17% | 16.57% | yes |
| findings.csv F807 | ZL3b-A Final y/t share | 7% | 7.40% | yes |
| findings.csv F807 | ZL3b-B Final y/t share | 1% | 1.08% | yes |
| findings.csv F807 | ZL3b-A start closing share | 53% | 52.63% | yes |
| findings.csv F807 | IT2a-A start closing share | 43% | 42.64% | yes |
| findings.csv F807 | GC2a-A start closing share | 30% | 30.15% | yes |
| findings.csv F807 | ZL3b-A First matched excess | +.27 | +0.272722 | yes |
| findings.csv F807 | ZL3b-B First matched excess | +.21 | +0.207028 | yes |
| findings.csv F807 | ZL3b-B Final matched excess | -.02 | -0.023794 | yes |
| README:3 | paragraph-final core excess above 0, six samples | holds | holds | yes |
| README:4 | B line-start closing unit carries, three readings | holds | holds | yes |
| README:46 | long words only: four ZL classifications unchanged | holds | holds | yes |
| README:46 | long words only: B opening carried by closing unit, three readings | holds | holds | yes |
| findings.csv F807 | matched line-start intervals above 0, six samples | holds | holds | yes |
| README matched | B paragraph-end matched intervals include 0 | holds | holds | yes |
