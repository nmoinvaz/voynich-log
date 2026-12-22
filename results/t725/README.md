# T725 · Which closing units rise on B's line-opening words?

**Verdict by the registered rule: long-unit habit.** `aiin` opens B's continuing lines 1.67 to 1.79 times as often as a
random word of the same line in all three readings, and no one-glyph unit rises in any. The rule passes, but unit
length does not sort the risers: `or` and `ol`, with one glyph before the final, rise in all three readings too.

[Plan](plan.md) · [Gate](gate.md) · [All tables](tables.md) · [Issue #328](https://github.com/nmoinvaz/voynich-log/issues/328)

![Extra opening words by closing unit in B](t725.svg)

## B, continuing lines

Ratio is opens over the count a random word of the same line would give. Every shown ratio passes BH at .05 unless
marked. Length is the unit's share of the closing-unit length excess that T715 measured, in glyphs.

| Unit | Class | ZL ratio | IT2a ratio | GC2a ratio | ZL length |
|---|---|---:|---:|---:|---:|
| aiin | long | 1.72 | 1.67 | 1.79 | +.265 |
| ain | long | 1.22 | 1.20 | 1.29 | +.044 |
| or | middle | 1.95 | 1.91 | 1.98 | +.052 |
| ol | middle | 1.53 | 1.64 | 1.57 | +.065 |
| ar | middle | 1.20 | 1.23 | 1.20 (ns) | +.029 |
| air | long | untested | untested | 2.45 | |
| al | middle | 0.74 | 0.73 | 0.68 | -.029 |
| y | short | 0.80 | 0.80 | 0.77 | -.104 |
| l | short | untested | untested | 0.59 | |

`aiin` alone accounts for the whole of T715's B excess: +.265 of +.242 in ZL, +.246 of +.244 in IT2a, +.246 of +.209
in GC2a. The fall of `y` and of the rarer units offsets the other risers.

## Which words

The risers are mostly short words with `s`, `d`, `p` or `t` before the unit.

| Reading | Extra `aiin` openers | From `daiin` and `saiin` |
|---|---:|---:|
| ZL3b | 85 | 68 |
| IT2a | 80 | 61 |
| GC2a | 76 | 54 |

`sol`, `sar`, `sain` and `sor` open lines at 3.8 to 7.8 times their expected rate, while `qokain`, `qokaiin` and
`okaiin` run from 0.4 to 1.6 times theirs. This design sets the first glyph aside. It cannot say whether a line favors
the unit, the first glyph or the whole word.

## Gate

The planted unit is `aiin` in every cell.

| Cell | Continuing lines, found | Paragraph-final words, found |
|---|---:|---:|
| ZL3b B | 20 of 20 | 15 of 20, untestable |
| IT2a B | 20 of 20 | 18 of 20 |
| GC2a B | 20 of 20 | 16 of 20 |
| ZL3b A | 20 of 20 | 1 of 20, untestable |
| IT2a A | 20 of 20 | 11 of 20, untestable |
| GC2a A | 20 of 20 | 0 of 20, untestable |

## Beside

- **A differs.** `or` rises (1.78 to 1.83) and `aiin` does not pass (1.08 to 1.13). `y` falls, as in B.
- **Paragraph-first lines.** Without them `aiin` rises more in B (1.81 to 1.91). `ain` stops passing in IT2a
  (BH p .094), and `ar` in all three.
- **Middle units counted as long.** Same verdict.
- **Paragraph-final words, B.** `y` rises (1.16 to 1.20) and `aiin` is level (0.88 to 0.99). `am` rises 5.4 times in
  GC2a; ZL and IT2a show 25 and 29 openers against 5.6 and 6.5 expected, just under the floor. ZL3b fails its gate.

## Limits

- The 30-opener floor looks at the outcome: a unit expected below 30 is tested only when it rose. Among continuing
  lines only GC2a `air` (12.7 expected) is such a case. It does not decide the verdict. In the final-word cells it
  affects `am` and IT2a A `aiin`, and ZL3b B had 4 of 20 unplanted shuffles with a passing unit.
- "Long" is read as written, two or more glyphs before the final. `or`, `ol`, `ar` and `al` are neither long nor short.
- T632 planted no rise. The gate uses T685's swap plant on T632's null.
- The gate is easy for `aiin` on continuing lines. No weaker plant was run.

## Controls

- T715's `baseline` reproduced the T667 and T704 comparisons.
- The unit lengths equal T715's closer lengths word by word, and summed over units they give T715's Closer figure in
  all 12 cells.
- Exact p matches every combination of a toy set of lines. Plant counts match T685's `plant`.
- The length check stopped the first scoring run: the final-word cells were scoring each line's first word. Nothing
  had been written. Final lines are now reversed on loading; the gate shuffles from sorted words and is unchanged.
- The faults `unit`, `tail`, `bh`, `plant`, `verdict` and `length` each stop the run.

## Reproduction

From the worktree root, with the T652 manuscript sources in the `dl` folder:

```sh
run_units() {
    nice -n 10 uv run --no-project --python 3.14 --with numpy==2.3.5 python -I -B scripts/t725_units.py \
        ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl "$@"
}
run_units gate | diff -u results/t725/gate.md -
run_units score | diff -u results/t725/tables.md -
python3 -B scripts/t725_graph.py
```

One process, about 15 s for each of `gate` and `score`.
