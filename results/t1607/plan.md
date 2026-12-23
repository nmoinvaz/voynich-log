# T1607 plan: T1600 again, with a planted control at the full ZL3b effect

Issue #1210. A new test, not a recount. It asks T1600's question: do Feaster's ch/sh, o/qo and t/k
drifts (ICVM 2022, CEUR-WS Vol-3313 paper 12) hold mid-line in GC2a? GC2a decides. ZL3b is exploratory.
No decoding: positions of words are measured.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

- GC2a, in T1600: twin pair lists from mid-line counts, the null 99th percentiles, and planted and
  unplanted shuffled copies. No observed GC2a D, strata difference, twin direction count or group value
  has been computed. None is computed here until that pair's gate has passed.
- ZL3b, in T1600: every value, including the three D that size the plants.

## Inputs, loader, measures

Unchanged from [results/t1600/plan.md](../t1600/plan.md): the loader, the glyph units, the twin pairs
(mid-line types with 30 or more tokens each), rightwardness, D, the length-stratified difference, the
null (1,000 within-line shuffles, `random.Random(1600)`, 990th smallest as the 99th percentile), the
three-part pass rule, the groups and the three other loader readings. `scripts/t1600.py` is called, not
edited.

| File | SHA-256 |
|---|---|
| `dl/ivtff/GC2a-n.txt` | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `dl/ivtff/ZL3b-n.txt` | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| `results/t442/t442b_tables.json` | `688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f` |
| `scripts/t442_ivtff.py` | `0a5eb9421bd669ee12d9cb62cb44f7a42d082ed7c920e8a4a1035da1651317e4` |
| `scripts/t442_load.py` | `06c277702f5124df3a2ec4c79929b0aeae6c3889ed84715f79c3413f2364e339` |
| `scripts/t1600.py` | `d1d3a19c6fe7035771b65d3b8bbb633294d9d3efa9d158c504648839943e2237` |
| `results/t1600/control.json` | `b26056def2a32996bb797d13db4926668c370006444406193e3b38cb225cf6a6` |

## Plant size and power (from T1600's logged values, before any planted copy)

The plant for each pair is the ZL3b D that T1600 logged. Choice: the full-precision `zl_D` in
`results/t1600/control.json`, of which the issue's figures are roundings. The expected mean D of a
planted copy is that target. A pair needs a target of at least 1.5 times GC2a's null 99th percentile
(q99). A pair below that is `undecided` for lack of power and is not scored.

| Pair | Target | GC2a null q99 | 1.5 x q99 | Target / q99 | Expected margin over q99 | Powered |
|---|---:|---:|---:|---:|---:|---|
| ch / sh | +0.0542 | +0.0169 | +0.0254 | 3.21 | +0.0373 | yes |
| o / qo | +0.0335 | +0.0189 | +0.0284 | 1.77 | +0.0146 | yes |
| t / k | +0.0389 | +0.0185 | +0.0277 | 2.11 | +0.0204 | yes |

All three pairs are powered, so all three go to the control.

## Controls

As in T1600, one plant and one gate per pair: 20 planted and 20 unplanted within-line shuffled copies of
GC2a, each put through the whole three-part rule. The probability p of moving a family word is set by
T1600's bisection until the mean D over 200 copies equals the target. Seeds are T1600's.

- Positive: at least 18 of 20 planted copies pass.
- Negative: at most 1 of 20 unplanted copies passes.
- A pair that misses either bar is `control-failed`, and its GC2a values are not computed.

The unplanted copies have T1600's seeds and p = 0, so they are T1600's copies. Their pass counts are
already known (ch/sh 1, o/qo 0, t/k 0). The negative control is therefore not new evidence.

## Verdict

Per pair: `undecided` (no power, or fewer than 5 GC2a twin pairs), `control-failed`, `passes` or
`fails`. Overall, T1600's code, unchanged:

| Pair outcomes | Verdict |
|---|---|
| all three pass | supported |
| all three fail | refuted |
| at least one passes and at least one fails | mixed |
| otherwise, any pair control-failed | control-failed |
| otherwise | undecided |

Choice: the issue says "mixed otherwise" and also "control-failed for a pair that misses its gate". As in
T1600, an ungraded pair is never counted as a pass or a fail.

## Departures from T1600's code

`scripts/t1607.py` imports `scripts/t1600.py` and replaces two of its functions at run time.

1. Plant size, the change the issue asks for. `calibrate` receives twice the target that `run_control`
   passes, which is the full ZL3b D, and `control.json` and `control.md` record that as the target.
2. Outputs go to `results/t1607/`, and the four Markdown titles read T1607.
3. It stops if a ZL3b D differs from T1600's logged value, if a pair's target is under 1.5 x q99, or if a
   recomputed q99 differs from the logged one.

`scripts/t1607_graph.py` and `scripts/t1607_repeat.sh` are this task's graph and repeat runs.

## Commands

Python 3.14, standard library, `nice -n 10`, at most 2 processes.

```
python3.14 -B -s scripts/t1607.py check
python3.14 -B -s scripts/t1607.py pairs   <dl>
python3.14 -B -s scripts/t1607.py control <dl>
python3.14 -B -s scripts/t1607.py score   <dl>
bash scripts/t1607_repeat.sh <dl> <scratch>
```

The control is committed before `score`. Each output is then made again under `PYTHONHASHSEED` 0 to 4
and compared byte for byte.
