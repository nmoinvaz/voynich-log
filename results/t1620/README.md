# T1620: do the v101 letterforms drift along the line?

**Verdict: undecided.** Only one of six families, `d` (v101 `7` and `8`), can see a shift of .03. The rule
needs two. `d` itself does not pass: p = .0200 against a bar of .01. Rule and choices: [plan.md](plan.md).

This says nothing either way about the other five families. It is not a finding that the letterforms hold
steady.

## Control, scored first (deciding)

Bar: at least 18 of 20 planted copies pass the null's 99th percentile of S, and at most 1 of 20 unplanted.
The plant adds .03 to the rightwardness of one variant.

| Family | v101 codes | Mid-line tokens | Twin tokens | Planted | Null q99 of S | Planted pass | Unplanted pass | Decidable |
|---|---|---|---|---|---:|---:|---:|---|
| d | 7 / 8 | 1,828 / 6,488 | 1,595 / 4,754 | `7` | 6.42e-05 | 20 | 0 | yes |
| f | f / u | 138 / 107 | 37 / 35 | `u` | 5.02e-03 | 0 | 0 | no |
| o | A / o | 459 / 16,243 | 368 / 5,923 | `A` | 6.75e-05 | 6 | 0 | no |
| p | g / j | 398 / 361 | 200 / 203 | `g` | 9.28e-04 | 1 | 0 | no |
| sh | 2 / 3 / 5 | 2,376 / 409 / 297 | 1,741 / 334 / 244 | `5` | 2.60e-04 | 3 | 0 | no |
| y | ( / 9 | 284 / 11,655 | 249 / 6,116 | `(` | 6.34e-05 | 4 | 0 | no |

## GC2a (deciding)

| Family | S | Null median | Null q99 | p | Holm bar (bar) | Difference, `7` minus `8` | Result |
|---|---:|---:|---:|---:|---:|---:|---|
| d | 4.93e-05 | 4.29e-06 | 6.42e-05 | .0200 | .0100 | +.0175 | does not pass |

No other family gets an S or a p.

![Each control copy's S over its family's null 99th percentile, and d's observed S](control.svg)

## Reported, not deciding

Mid-line rightwardness over all lines. "Mean" is over every mid-line token of the variant. "Within" is its
twin tokens' mean minus that of their word type.

| Family | Variant | Mean | Within | Decidable |
|---|---|---:|---:|---|
| d | `7` | .523 | +.012 | yes |
| d | `8` | .514 | -.004 | yes |
| f | `f` | .513 | +.000 | no |
| f | `u` | .492 | -.000 | no |
| o | `A` | .512 | +.011 | no |
| o | `o` | .497 | -.001 | no |
| p | `g` | .574 | +.024 | no |
| p | `j` | .510 | -.024 | no |
| sh | `2` | .426 | -.006 | no |
| sh | `3` | .444 | +.014 | no |
| sh | `5` | .461 | +.021 | no |
| y | `(` | .477 | -.007 | no |
| y | `9` | .496 | +.000 | no |

The gaps in the undecidable families were not tested, and their controls show the test cannot tell gaps
of this size from shuffling. `p`'s is the largest and rests on about 200 twin tokens a side.

`d`, `7` minus `8` within word types, by group:

| Group | Difference | Twin tokens `7` / `8` |
|---|---:|---:|
| Currier A | +.042 | 141 / 876 |
| Currier B | +.016 | 1,433 / 3,685 |
| hand 1 | +.038 | 118 / 833 |
| hand 2 | +.019 | 760 / 1,734 |
| hand 3 | +.020 | 530 / 1,461 |
| hand 4 | -.034 | 2 / 6 |
| hand 5 | +.022 | 50 / 89 |

No group is tested. Every family and group, with counts and means, is in [score.md](score.md). `?` there
means the page header names no language or hand.

## Davis's hand markers

The issue names the gallows' loops and the end stroke of a final `n` or `m`. The paper was not read in
this task.

- Final `n` and `m`: no family. Only `N` renders to `n`. `m` has `p` (231 mid-line) and `Q` (6).
- Gallows: `k` has `h` (7,148) and `W` (56), and `t` has `k` alone, so neither is a family. `p` (`g`, `j`)
  and `f` (`f`, `u`) are, and neither is decidable. It was not checked that these code pairs record the
  loop features Davis uses.
- `d`, `o`, `sh` and `y` are not among the forms the issue names.

So the test does not reach the forms the hypothesis is about.

## How far this goes

- GC2a is Claston's reading. No second transcription records these forms.
- The control passes a family at its own 99th percentile. With one decidable family the Holm bar was the
  same .01. A shift much under .03 can be missed.
- `d` at p = .02 is neither a pass nor evidence that the two forms hold steady.
- This is a measure of word position. It gives no cause and no reading.

## Choices the rule left open

All are in the [plan](plan.md) and were fixed before any position was computed.

- One glyph is one unit; twins share the word type and the glyph's place in the word.
- The "quadratic form over variant means" is diagonal: each variant's squared mean weighted by its twin
  tokens. It ignores the covariance between variants.
- Words with `!`, a v101 `sh` shape, are kept. T1607 dropped them.
- The plant goes to the variant with the fewest twin tokens.

## What the plan got wrong

Nothing found. No bar was changed.

## Commands

From the repository root, `nice -n 10`, Python 3.14 standard library. `<dl>` is the download folder.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1620.py check` | 0 |
| `python3.14 -I -B scripts/t1620.py list <dl>` | 0 |
| `python3.14 -I -B scripts/t1620.py control <dl>` | 0 |
| `python3.14 -I -B scripts/t1620.py score <dl>` | 0 |
| `python3.14 -B -s scripts/t1620_graph.py` | 0 |
| `sh scripts/t1620_repeat.sh <dl> <scratch>` | 0 |

The last command remakes `list`, `control` and `score` once more and under `PYTHONHASHSEED` 0 to 4, and
compares six outputs each time with the committed ones. All 36 comparisons are byte-identical.
