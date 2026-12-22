# T738 · Do the line-edge word lengths appear at drawing gaps?

Run for [#341](https://github.com/nmoinvaz/voynich-log/issues/341). Manuscript counts only.

**No verdict.** Every gate cell is untestable: a planted shift of half the line trait was found in 0 to 13 of 20 trials,
under the 16 needed. The observed values are description only. In them the word before a drawing is short in A and B,
and the word after a drawing is long in B.

![D beside drawing gaps with the line traits](t738.svg)

## Observed D

Target minus the other words, in the section's continuing-line word SD, with 95% page intervals. "Rest of the segment"
is the registered comparison. The other two are beside it.

| Target | Cell | Words | Line trait | Rest of the segment | Line-edge words out | Rest of the line |
|---|---|---:|---:|---:|---:|---:|
| First | ZL3b-A | 197 | +.181 | +.100 (-.037, +.234) | +.073 (-.113, +.304) | -.123 (-.261, -.007) |
| First | ZL3b-B | 160 | +.148 | +.377 (+.196, +.591) | +.240 (+.007, +.504) | +.267 (+.088, +.476) |
| First | IT2a-A | 210 | +.185 | +.061 (-.086, +.214) | +.001 (-.206, +.214) | -.104 (-.255, +.043) |
| First | IT2a-B | 162 | +.158 | +.495 (+.319, +.705) | +.345 (+.168, +.568) | +.394 (+.217, +.591) |
| Last | ZL3b-A | 407 | +.011 | -.244 (-.397, -.103) | -.113 (-.277, +.040) | -.182 (-.314, -.055) |
| Last | ZL3b-B | 176 | -.245 | -.405 (-.610, -.203) | -.425 (-.623, -.210) | -.303 (-.479, -.117) |
| Last | IT2a-A | 429 | -.041 | -.312 (-.447, -.188) | -.195 (-.332, -.058) | -.250 (-.367, -.142) |
| Last | IT2a-B | 171 | -.352 | -.520 (-.731, -.339) | -.541 (-.738, -.349) | -.419 (-.604, -.248) |

- **Before a drawing.** All four segment values are below 0. A's lines do not end on a short word (+.011, -.041), yet
  the word before a drawing is short there too.
- **The line-edge words matter in A.** Dropping the line's first and last words from the comparison shrinks A's
  before-drawing value by 54% (ZL) and 37% (IT). B's hardly moves.
- **After a drawing.** B's word is long, +.24 to +.49. A's segment values are near 0, and their intervals also hold the
  line trait.
- The three comparisons give the same verdict (none) in every reading and target.

## Gate

Found out of 20. Testable needs 16.

| Target | Cell | Planted | Rest of the segment | Line-edge words out | Rest of the line |
|---|---|---:|---:|---:|---:|
| First | ZL3b-A | +.091 | 5 | 2 | 4 |
| First | ZL3b-B | +.074 | 2 | 4 | 7 |
| First | IT2a-A | +.092 | 2 | 3 | 5 |
| First | IT2a-B | +.079 | 5 | 2 | 3 |
| Last | ZL3b-A | +.006 | 0 | 0 | 2 |
| Last | ZL3b-B | -.122 | 7 | 7 | 7 |
| Last | IT2a-A | -.021 | 2 | 1 | 1 |
| Last | IT2a-B | -.176 | 12 | 13 | 11 |

The segment intervals are ±.13 to ±.20 wide and the planted shifts are .006 to .176. A's last-word trait is close to 0,
so half of it could not be found at this size. [after.md](after.md) has every half-width.

## Targets

| Reading | Section | Lines | With a gap | First | Last |
|---|---|---:|---:|---:|---:|
| ZL3b | A | 1557 | 428 | 197 | 407 |
| ZL3b | B | 2466 | 177 | 160 | 176 |
| IT2a | A | 1557 | 456 | 210 | 429 |
| IT2a | B | 2466 | 170 | 162 | 171 |

Hand 3's A lines have no gaps. Most B targets are hand 2's. The split by hand is in [tables.md](tables.md).

## Method and controls

- [plan.md](plan.md) (e3c5afc7) and [gate.md](gate.md) (b02d5ed9) were committed before any observed D.
- The segment reader gives T328's words and gap flags line for line in both readings.
- T667's First and Main rows reproduce in all four cells.
- Fixtures cover the gap rule, targets, comparisons, page weighting, gate direction and verdict. Six planted faults
  (`--mutate=segment|target|interior|page|side|verdict`) each fail.
- A second reader, without T328's code, gives the same counts, lengths and D in all eight segment cells
  ([after.md](after.md)).
- A rerun of score is byte-identical.

## Reproduction

```sh
uv run --no-project --python 3.14 --with numpy==2.3.5 python -I -B scripts/t738_gaps.py \
    ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl score
```

`fixture`, `gate` and `score` take about 1 s each. `t738_after.py` takes the same first four arguments, and
`t738_graph.py` takes none.

The numbers are in [observed.json](observed.json).
