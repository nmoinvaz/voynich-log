# T733 · aiin itself, or the glyph before it?

Run for [#336](https://github.com/nmoinvaz/voynich-log/issues/336). Manuscript counts only.

**Mixed.** Holding the first glyph fixed, `aiin` opens B's continuing lines 1.17, 1.17 and 1.21 times as often as a
random stratum-mate (ZL3b-n, IT2a-n, GC2a-n). ZL and IT include 1, GC just clears it (1.001). On the same lines the
unrestricted ratio is 1.51, 1.44 and 1.67, so the first glyph accounts for a good part of the excess and what is left
is borderline.

![aiin ratio with and without the first glyph held](t733.svg)

## Verdicts

| Unit | ZL3b-B | IT2a-B | GC2a-B | Gate, B (of 20) | Verdict |
|---|---:|---:|---:|---|---|
| `aiin` | 1.169 (0.998–1.326) | 1.172 (0.986–1.351) | 1.209 (1.001–1.406) | 18, 19, 19 | **mixed** |
| `or` | 1.193 (0.827–1.544) | 1.241 (0.919–1.593) | 1.069 (0.709–1.414) | 10, 11, 5 | no verdict |
| `ol` | 1.144 (0.905–1.387) | 1.118 (0.885–1.339) | 1.177 (0.899–1.430) | 18, 19, 13 | first-glyph habit |

The ratio is sum of opens over sum of expected, with 95% page intervals. All six gates of every unit are in
[gate.md](gate.md). The gate misses come from plants that could not be completed: too few lines had a stratum-mate to
exchange.

## What the test sees

| | ZL3b-B | IT2a-B | GC2a-B |
|---|---:|---:|---:|
| continuing lines | 1414 | 1439 | 1362 |
| lines kept | 610 | 618 | 575 |
| `aiin` openers | 202 | 198 | 172 |
| `aiin` openers kept | 71 | 68 | 64 |
| `d` + `aiin` openers, all / kept | 62 / 19 | 57 / 17 | 54 / 18 |
| `s` + `aiin` openers, all / kept | 32 / 4 | 32 / 3 | 25 / 2 |

A line counts only if it holds a second word with the opener's first glyph. `saiin` is all but untested: most
`s`-initial openers are the only `s`-word on their line.

## Like for like

Both series use the same kept lines. The first is T725's whole-line null, the second holds the first glyph.

| Ratio | Null | ZL3b-B | IT2a-B | GC2a-B |
|---|---|---:|---:|---:|
| opens over expected | whole line | 1.511 | 1.443 | 1.669 |
| opens over expected | first glyph held | 1.169 | 1.172 | 1.209 |
| line-matched | whole line | 1.604 | 1.526 | 1.804 |
| line-matched | first glyph held | 1.307 | 1.307 | 1.383 |

Opens over expected counts the opener in its own comparison group. That pulls the ratio toward 1, more so for a group
of 3 words (held) than for a line of 10 (whole). Line-matched leaves the opener out. By the registered ratio the first
glyph takes 61% to 69% of the excess; line-matched it takes 42% to 52%. The line-matched whole-line column was added
after the result ([after.md](after.md)).

## The reverse: first glyph with the closing unit held

| Opener's first glyph | ZL3b-B | IT2a-B | GC2a-B |
|---|---:|---:|---:|
| `p` | 3.09 | 3.10 | 3.07 |
| `t` | 2.21 | 2.25 | 2.18 |
| `s` | 1.89 | 1.83 | 1.91 |
| `y` | 1.85 | 2.00 | 1.78 |
| `d` | 1.50 | 1.50 | 1.50 |
| `q` | 0.91 | 0.89 | 0.93 |
| `k` | 0.74 | 0.85 | 0.82 |
| `sh` | 0.65 | 0.72 | 0.76 |
| `o` | 0.59 | 0.56 | 0.58 |
| `l` | 0.54 | 0.59 | 0.50 |
| `ch` | 0.37 | 0.32 | 0.35 |

`p`, `t`, `s`, `y` and `d` rise, and `sh`, `o`, `l` and `ch` fall, with intervals clear of 1 in all three readings.
The first-glyph preference stands without help from the closing unit.

## How near the edges

- `aiin` is mixed rather than first-glyph habit because GC2a's point, 1.209, is over the 1.2 bar by 0.009. It is not a
  unit habit because ZL and IT include 1.
- Under 100 other bootstrap seeds the interval lies above 1 in 48 (ZL), 0 (IT) and 15 (GC). The verdict is the same
  under each: IT never clears 1, and GC's point does not move.
- The gate shows the test finds a rise of 1.5 on the registered scale. The observed 1.17 is far smaller, so an
  interval that includes 1 is weak evidence of no preference.
- `ol`'s first-glyph call depends on the ratio. Line-matched it is 1.25 and 1.21 in ZL and IT, over the 1.2 bar.

## Beside: A

A's `aiin` gates are untestable (13, 12, 13). `or` keeps a rise inside first-glyph strata in all three readings
(1.51, 1.52, 1.45; intervals above 1), though its gates are untestable too (11, 14, 5).

## Method and controls

- [plan.md](plan.md) and [gate.md](gate.md) were committed before any observed share.
- With all words in one stratum the code gives T725's opens and expected counts for `aiin`, `or` and `ol` in all six
  cells.
- Fixtures cover the stratum-mates, floor, line-matched null, exact p, page weighting, plant and verdict. Five planted
  faults (`--mutate=mate|matched|page|plant|verdict`) each fail.
- A second count without the stratum code matches the `aiin` kept lines, opens and expected in all six cells.
- A rerun of score is byte-identical.

## Reproduction

```sh
uv run --no-project --python 3.14 --with numpy==2.3.5 python -I -B scripts/t733_strata.py \
    ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl score
```

`fixture`, `gate` and `score` take about 15 s each. `t733_after.py` takes the same first four arguments, and
`t733_graph.py` takes none.

Tables are in [gate.md](gate.md), [tables.md](tables.md) (`score`'s output: pooled, coverage, strata,
reverse) and [after.md](after.md). The numbers are in [observed.json](observed.json) and [after.json](after.json).
