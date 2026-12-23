supported

# T1172: replay of T727

Every decisive number in `results/t727` and F816 reproduces. `tables.md` and
`t727.svg` are byte-identical to the originals. No replayed file differs. Full
replay under the [plan](plan.md), no subset.

One wording limit, not a replay mismatch: F816 says "first words change by under
.03". That holds for ZL3b (-.029 in A, -.001 in B), the reading the neighboring
numbers come from. It does not hold for GC2a A, which changes -.040022
(`results/t727/tables.md` line 45, same value replayed). GC2a B changes +.029.

## Files

| Original | Replayed | Result |
|---|---|---|
| `results/t727/tables.md` | `replay/tables.md` | byte-identical |
| `results/t727/t727.svg` | `replay/t727.svg` | byte-identical |

`replay/graph.txt` is the graph script's printed table. T727 committed no copy.
`plan.md` and `README.md` in `results/t727` are hand-written and have no replay.

## Commands and exit codes

`py` and `joins` are defined in the [plan](plan.md). Python 3.14.7, NumPy 2.5.5
(T727 used 2.5.4). Each run took under 10 s.

| Command | Exit | Note |
|---|---:|---|
| `joins control` | 0 | includes the T723 gate and table reproduction |
| `joins score` | 0 | `replay/tables.md` |
| `joins score`, second run | 0 | same output |
| `joins control --mutate=comma` | 1 | `first join` |
| `joins control --mutate=overlap` | 1 | `overlapping exclusions` |
| `joins control --mutate=threshold` | 1 | `strict threshold` |
| `joins control --mutate=prior` | 1 | `T723 gate` |
| `py scripts/t1172_t727_graph.py` | 0 | `replay/t727.svg`, `replay/graph.txt` |
| `py scripts/t1172_compare.py > compare.md` | 0 | the table below, 113 rows, 1 `NO` (the wording limit) |

The graph copy first ran before `replay/tables.md` had been written, because a
shell filter in the run wrapper failed. It stopped with `missing contrast`,
exit 1. The rerun with the tables in place gave the file above.

`scripts/t1172_t727_graph.py` differs from `t727_graph.py` only in its output
folder, `results/t1172/replay`.

## Compared numbers

Replayed values are rounded to the logged precision.

| Source | Number | Logged | Replayed | Match |
|---|---|---:|---:|---|
| README | ZL3b-A continuing last: paired lines | 827 | 827 | yes |
| README | ZL3b-A continuing last: gap difference | +7.96 | +7.96 | yes |
| README | ZL3b-A continuing last: low | 5.43 | 5.43 | yes |
| README | ZL3b-A continuing last: high | 10.48 | 10.48 | yes |
| README | ZL3b-A continuing last: split D | +.009 | +.009 | yes |
| README | ZL3b-A continuing last: joined D | +.152 | +.152 | yes |
| README | ZL3b-A continuing last: change | +.143 | +.143 | yes |
| README | ZL3b-A continuing last: low | .084 | .084 | yes |
| README | ZL3b-A continuing last: high | .204 | .204 | yes |
| README | ZL3b-A continuing first: paired lines | 812 | 812 | yes |
| README | ZL3b-A continuing first: gap difference | +.32 | +.32 | yes |
| README | ZL3b-A continuing first: low | -1.76 | -1.76 | yes |
| README | ZL3b-A continuing first: high | 2.49 | 2.49 | yes |
| README | ZL3b-A continuing first: split D | +.184 | +.184 | yes |
| README | ZL3b-A continuing first: joined D | +.155 | +.155 | yes |
| README | ZL3b-A continuing first: change | -.029 | -.029 | yes |
| README | ZL3b-A continuing first: low | -.077 | -.077 | yes |
| README | ZL3b-A continuing first: high | .022 | .022 | yes |
| README | ZL3b-A paragraph last: paired lines | 137 | 137 | yes |
| README | ZL3b-A paragraph last: gap difference | +6.49 | +6.49 | yes |
| README | ZL3b-A paragraph last: low | -.50 | -.50 | yes |
| README | ZL3b-A paragraph last: high | 13.22 | 13.22 | yes |
| README | ZL3b-A paragraph last: split D | +.465 | +.465 | yes |
| README | ZL3b-A paragraph last: joined D | +.532 | +.532 | yes |
| README | ZL3b-A paragraph last: change | +.067 | +.067 | yes |
| README | ZL3b-A paragraph last: low | -.102 | -.102 | yes |
| README | ZL3b-A paragraph last: high | .231 | .231 | yes |
| README | ZL3b-B continuing last: paired lines | 1430 | 1430 | yes |
| README | ZL3b-B continuing last: gap difference | +7.57 | +7.57 | yes |
| README | ZL3b-B continuing last: low | 5.71 | 5.71 | yes |
| README | ZL3b-B continuing last: high | 9.40 | 9.40 | yes |
| README | ZL3b-B continuing last: split D | -.245 | -.245 | yes |
| README | ZL3b-B continuing last: joined D | -.093 | -.093 | yes |
| README | ZL3b-B continuing last: change | +.153 | +.153 | yes |
| README | ZL3b-B continuing last: low | .102 | .102 | yes |
| README | ZL3b-B continuing last: high | .199 | .199 | yes |
| README | ZL3b-B continuing first: paired lines | 1414 | 1414 | yes |
| README | ZL3b-B continuing first: gap difference | +1.36 | +1.36 | yes |
| README | ZL3b-B continuing first: low | -.03 | -.03 | yes |
| README | ZL3b-B continuing first: high | 2.70 | 2.70 | yes |
| README | ZL3b-B continuing first: split D | +.148 | +.148 | yes |
| README | ZL3b-B continuing first: joined D | +.147 | +.147 | yes |
| README | ZL3b-B continuing first: change | -.001 | -.001 | yes |
| README | ZL3b-B continuing first: low | -.038 | -.038 | yes |
| README | ZL3b-B continuing first: high | .035 | .035 | yes |
| README | ZL3b-B paragraph last: paired lines | 420 | 420 | yes |
| README | ZL3b-B paragraph last: gap difference | +1.91 | +1.91 | yes |
| README | ZL3b-B paragraph last: low | -1.21 | -1.21 | yes |
| README | ZL3b-B paragraph last: high | 5.23 | 5.23 | yes |
| README | ZL3b-B paragraph last: split D | +.265 | +.265 | yes |
| README | ZL3b-B paragraph last: joined D | +.238 | +.238 | yes |
| README | ZL3b-B paragraph last: change | -.028 | -.028 | yes |
| README | ZL3b-B paragraph last: low | -.103 | -.103 | yes |
| README | ZL3b-B paragraph last: high | .057 | .057 | yes |
| README | ZL3b-A continuing first: D before removal | +.223 | +.223 | yes |
| README | ZL3b-A continuing first: lines with marks | 438 | 438 | yes |
| README | ZL3b-A continuing first: marked D | +.284 | +.284 | yes |
| README | ZL3b-A continuing first: lines left | 207 | 207 | yes |
| README | ZL3b-A continuing first: remaining D | +.095 | +.095 | yes |
| README | ZL3b-A continuing first: low | -.026 | -.026 | yes |
| README | ZL3b-A continuing first: high | .222 | .222 | yes |
| README | GC2a-A continuing first: D before removal | +.200 | +.200 | yes |
| README | GC2a-A continuing first: lines with marks | 402 | 402 | yes |
| README | GC2a-A continuing first: marked D | +.238 | +.238 | yes |
| README | GC2a-A continuing first: lines left | 188 | 188 | yes |
| README | GC2a-A continuing first: remaining D | +.120 | +.120 | yes |
| README | GC2a-A continuing first: low | -.001 | -.001 | yes |
| README | GC2a-A continuing first: high | .253 | .253 | yes |
| README | ZL3b-B paragraph last: D before removal | +.338 | +.338 | yes |
| README | ZL3b-B paragraph last: lines with marks | 245 | 245 | yes |
| README | ZL3b-B paragraph last: marked D | +.441 | +.441 | yes |
| README | ZL3b-B paragraph last: lines left | 82 | 82 | yes |
| README | ZL3b-B paragraph last: remaining D | +.031 | +.031 | yes |
| README | ZL3b-B paragraph last: low | -.157 | -.157 | yes |
| README | ZL3b-B paragraph last: high | .212 | .212 | yes |
| README | GC2a-B paragraph last: D before removal | +.231 | +.231 | yes |
| README | GC2a-B paragraph last: lines with marks | 267 | 267 | yes |
| README | GC2a-B paragraph last: marked D | +.333 | +.333 | yes |
| README | GC2a-B paragraph last: lines left | 92 | 92 | yes |
| README | GC2a-B paragraph last: remaining D | -.064 | -.064 | yes |
| README | GC2a-B paragraph last: low | -.232 | -.232 | yes |
| README | GC2a-B paragraph last: high | .092 | .092 | yes |
| README | B continuing last joined low | -.163 | -.163 | yes |
| README | B continuing last joined high | -.024 | -.024 | yes |
| README | B continuing last half full D | -.122 | -.122 | yes |
| README | GC B continuing last change | +.009 | +.009 | yes |
| README | GC B continuing last change low | -.029 | -.029 | yes |
| README | GC B continuing last change high | .050 | .050 | yes |
| F816 | ZL B paragraph last split D | +.265 | +.265 | yes |
| F816 | ZL B paragraph last joined D | +.238 | +.238 | yes |
| F816 | GC2a B paragraph last split D | +.166 | +.166 | yes |
| F816 | GC2a B paragraph last joined D | +.145 | +.145 | yes |
| F816 | ZL B continuing last joined D | -.093 | -.093 | yes |
| F816 | joined low | -.163 | -.163 | yes |
| F816 | joined high | -.024 | -.024 | yes |
| F816 | ZL B continuing last split D | -.245 | -.245 | yes |
| F816 | GC2a B continuing last change | +.009 | +.009 | yes |
| F816 | ZL A continuing last change | +.143 | +.143 | yes |
| F816 | A change low | +.084 | +.084 | yes |
| F816 | A change high | +.204 | +.204 | yes |
| F816 | ZL B continuing last change | +.153 | +.153 | yes |
| F816 | B change low | +.102 | +.102 | yes |
| F816 | B change high | +.199 | +.199 | yes |
| F816 | ZL B paragraph last marked D | +.441 | +.441 | yes |
| F816 | ZL B paragraph last unmarked D | +.031 | +.031 | yes |
| F816 | GC2a B paragraph last marked D | +.333 | +.333 | yes |
| F816 | GC2a B paragraph last unmarked D | -.064 | -.064 | yes |
| F816 | ZL B continuing last gap difference, points | +7.6 | +7.6 | yes |
| F816 | ZL3b-A first word change under .03 | < .03 | -0.028778 | yes |
| F816 | ZL3b-B first word change under .03 | < .03 | -0.000737 | yes |
| F816 | GC2a-A first word change under .03 | < .03 | -0.040022 | NO |
| F816 | GC2a-B first word change under .03 | < .03 | +0.028942 | yes |
| F816 | targets meeting the rule | 0 of 12 | 0 of 12 | yes |
