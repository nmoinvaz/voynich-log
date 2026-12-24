# T1635: does Currier A drift along the line when the classes are pooled?

**Verdict: control-failed.** A drift of B's size, planted in A, passes A's shuffle null at p below .01 in
16 of 20 copies. The bar is 18. A's own word order was not scored, so this task says nothing about whether
the drift is a habit of the B scribes or a property of the script. Rule and choices: [plan.md](plan.md).

![A's planted and unplanted copies against A's shuffle null](control.svg)

## Deciding values

| Value | Result | Bar | Met |
|---|---:|---|---|
| Planted copies with p below .01 | 16 of 20 | 18 or more | **no** |
| Unplanted copies with p below .01 | 0 of 20 | 1 or fewer | yes |
| p of Q_A | not computed | above .05 supports, below .01 refutes | - |
| Q_A against B's 200 draws at A's size | not computed | below the 2.5th percentile, or inside the central 95% | - |

The control was committed and posted on the issue before anything else was scored
([control.md](control.md), [plant.md](plant.md)). The score and IT2a phases were not run.

## Why the test cannot decide as fixed

**A pools 3 classes, not 15.** The issue's hypothesis assumes that pooling all 15 gives A power. Under the
rule's own floors, A lists 3 in GC2a ([pairs.md](pairs.md)):

| Planted class | Planted D (B's) | A's null sd | Planted D over sd |
|---|---:|---:|---:|
| `ch/sh` | +.0636 | .0153 | 4.2 |
| `a/o` | +.0224 | .0205 | 1.1 |
| `l/r` | -.0011 | .0140 | 0.1 |

`ch/sh` carries nearly all of the plant.

**B at A's size does not list A's classes.** From type counts over the 200 draws ([power.md](power.md)):

| Class | Draws holding it | A holds it |
|---|---:|---|
| `o/qo` | 200 | no |
| `t/k` | 200 | no |
| `d/e` | 200 | no |
| `l/r` | 200 | yes |
| `ch/sh` | 157 | yes |
| `a/o` | 0 | yes |

A draw holds 4 or 5 classes, and shares only 1 or 2 with A. So even with a passing control, the rule would
have compared Q_A over 3 classes with a Q over mostly other classes.

A test of this question needs one class list for both languages. That would be a new task with its own rule.

## How near the control was

Checked after the control failed, so it decides nothing. The same plant on 1,000 more shuffled copies of A
passes in 879 (87.9%), against a bar of 90% ([power.md](power.md)). The failure is a narrow one. The bar
was fixed, and it is not changed.

## What the plan got wrong

- **`a/o` has no size at A's scale.** No draw of B lists it, so its planted D came from all of B's lines,
  under the plan's fallback.

| Reading of `a/o`'s planted size | Planted copies passing | Verdict |
|---|---|---|
| As planned: B's D on all lines, +.0224 | 16 of 20, run | control-failed |
| No plant, since B at A's size lists no `a/o` | not run; it plants less, so I expect no more passes | control-failed |

- **The class mismatch was larger than the plan said.** The plan warned that a draw may list more classes
  than A. It did not foresee that no draw would list `a/o`.

## What is now seen

- B's median D at A's size for `ch/sh` and `l/r`, and B's `a/o` D on all its lines (+.0224).
- Not computed: D of `a/o` or `l/r` in A, any Q of A or B in manuscript order, and any IT2a value.

## Commands

From the repository root, `nice -n 10`, Python 3.14 standard library, at most 2 processes. `<dl>` is the
download folder.

| Command | Exit |
|---|---:|
| `python3.14 -B -s scripts/t1635.py check` | 0 |
| `python3.14 -B -s scripts/t1635.py pairs <dl>` | 0 |
| `bash scripts/t1635_run.sh plant <dl> <scratch>` | 0 |
| `bash scripts/t1635_run.sh control <dl> <scratch>` | 0 |
| `env PYTHONHASHSEED=0 python3.14 -B -s scripts/t1635_power.py <dl>` | 0 |
| `env PYTHONHASHSEED=1 python3.14 -B -s scripts/t1635_power.py <dl> --out <scratch>` | 0 |
| `python3.14 -B -s scripts/t1635_graph.py` | 0 |

`plant` and `control` are byte-identical under hash seeds 0 and 1, and so is `power`. `pairs` matches when
made again under seed 1, and the graph when made twice. No value depends on set order.

`scripts/t1635.py` imports `scripts/t1619.py` and `scripts/t1633.py` and edits neither.
