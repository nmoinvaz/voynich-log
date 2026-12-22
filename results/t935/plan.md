# T935: does a page that has written chedy write chedy again, rather than shedy?

The rule, gate and verdict words are those of issue #538, unchanged. Seeds are
`Random(f'935:{label}')`. Code: `scripts/t935_same.py`.

Run:

    uv run --no-project --with numpy --python 3.14 python -I -B scripts/t935_same.py gate ~/Source/voynich-research
    uv run --no-project --with numpy --python 3.14 python -I -B scripts/t935_same.py run ~/Source/voynich-research

Points the issue's text leaves open, fixed here before the gate ran:

1. A use is a ch, sh, k, t, a or o in a stratum of 10 or more. Smaller strata have no uses,
   so they take no number `s` and are never `y`. Strata sizes count every line.
2. `j'` and `y'` are eligible uses, like `j` and `y`.
3. "Next page" is the next page of the same section that has any use, in file order.
4. The gate's copies of one reading share one null, shuffled from the reading's own strata
   counts. It is the exact null for unplanted copies. Planted copies change the counts a
   little, so for them it is approximate.
5. The frame-block plant counts blocks over pages with P lines, in file order.
6. A frame-block or page-habit plant acts on every use, including first lines and small strata.
7. Neighbor edges are the previous word's last glyph and the next word's first glyph on the
   line, empty at a line's end. Two arms are reported: both edges differ, or either differs.
