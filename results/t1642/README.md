# T1642: does the drift reset at each line or build up through the paragraph?

Issue #1245. Verdict under [the plan](plan.md): **supported**.

In GC2a, at a fixed place on the line, the share of A forms (`ch`, `o`, `t`) rises with the glyphs
written since the paragraph began. The pooled slope is b_c = +.070, 95% interval +.041 to +.100.

This does not replace the in-line drift. With b_c in the same fit, b_r is still +.151.

Read the verdict with the two limits below: `t/k` goes the other way, and much of the slope comes from
the first line of each paragraph.

## Deciding values

| Value | Bar | Observed | Result |
|---|---|---|---|
| `planted_c` copies whose b_c interval excludes 0 | at least 18 of 20 | 20 | passes |
| `planted_r` copies whose b_c interval includes 0 | at least 18 of 20 | 19 | passes |
| Twin pairs in the smallest glyph pair | at least 5 | 19 (`ch/sh`) | passes |
| GC2a pooled b_c interval | above 0 for `supported` | +.0407 to +.1001 | above 0 |

The `refuted` branch (b_c within ±.03, b_r above 0) is not reached. b_r is +.1514, +.1184 to +.1822.

## By glyph pair and language

![b_c per glyph pair](score.svg)

b_c, not deciding except the pooled GC2a row with all lines. `*` marks an interval that includes 0.

| GC2a sample | ch / sh | o / qo | t / k | pooled |
|---|---:|---:|---:|---:|
| all | +.237 | +.070 | -.106 | +.070 |
| Currier A | +.329 | +.068* | -.122* | +.164 |
| Currier B | +.187 | +.072 | -.096 | +.046 |
| without first lines | +.087 | +.054* | -.015* | +.043 |
| own glyphs out of the total | +.236 | +.066 | -.102 | +.068 |
| r and c centred within twin | +.239 | +.071 | -.108 | +.070 |
| IT2a, all | +.262 | +.066 | -.129 | +.064 |
| IT2a, without first lines | +.081 | +.038* | -.040* | +.026* |

Full tables with b_r and intervals: [score.md](score.md). Controls: [control.md](control.md).

## Limits

- **The pairs disagree.** `ch/sh` builds up strongly and `o/qo` mildly. `t/k` falls: `t` is more common
  early in a paragraph. The pooled slope is a mix, not one habit shared by the three A forms.
- **First lines.** Without them the pooled slope is +.043 (+.004 to +.082), still above 0 but barely.
  `ch/sh` drops from +.237 to +.087 and `t/k` from -.106 to -.015. A straight line in c cannot tell a
  smooth build-up from a step after the first line.
- **IT2a without first lines** gives +.026 (-.014 to +.064). IT2a is exploratory and was not blind.
- **No cause.** The result does not say why the share rises.

## What the plan got wrong

1. **Plant size and band.** As first pushed (+.04, ±.02) the c control would have missed its bar about as
   often as it met it, and `refuted` could not be reached. The coordinator amended both before any b_r or
   b_c of the real text. The control had already started, was stopped, wrote nothing and was not read.
2. **Standard error.** The forecast from counts was .0137. The bootstrap gives about .0152 (half-width
   .0297 against .0269). This leaves almost no room for `refuted` inside ±.03. The verdict does not
   depend on it.
3. **"The forms build up."** The plan names `ch`, `o` and `t` together but decides on the pooled slope.
   - Pooled, as the rule is written: `supported`.
   - Each A form on its own: it holds for `ch` and `o` and fails for `t`, whose interval is wholly
     below 0.

## Commands

Python 3.14, standard library, `nice -n 10`, at most 2 processes.

| Command | Exit |
|---|---:|
| `python3.14 -B -s scripts/t1642.py check` | 0 |
| `python3.14 -B -s scripts/t1642.py pairs <dl>` | 0 |
| `python3.14 -B -s scripts/t1642.py control <dl>` | 0 |
| `python3.14 -B -s scripts/t1642.py score <dl>` | 0 |
| `bash scripts/t1642_repeat.sh <dl> <scratch>` | 0 |
| `python3.14 -B -s scripts/t1642_graph.py` | 0 |

The repeat remade pairs, control and score under `PYTHONHASHSEED` 0 to 4. All six files matched byte for
byte in every seed, so the spread is zero ([repeat.log](repeat.log)).
