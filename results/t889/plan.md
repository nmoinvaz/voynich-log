# T889 plan

The rule is in tasks.csv and issue #492. This file fixes what the rule leaves open, before any
adjacency on the manuscript.

It measures order only. No head is read and no crib is sought. The outputs hold counts, no words.

## Choices

- Paragraph: `<%>` to `<$>` over P loci. `[a:b]` takes the first reading. A rare-glyph code is one unit.
- Placebo: the line-2 openers of the paragraphs that have a line 2, paired in file order.
- Expected count: exact, sum of v(v-1) over the key counts, divided by n.
- Exchange: 100,000 draws for the manuscript margins and result, 10,000 per control list.
- Seeds: `Random(f'889:{label}')`, which also seeds numpy and the Naibbe encoder.
- Margin plant: an exchanged head count plus Binomial(n-1-count, .094), beside an exchanged line-2 count.
- Unsorted Naibbe list: random distinct Latin words as heads, another draw as line-2 openers.
- Timm pours: each of the 20 T795 texts cut into two runs of the recipe layout's lines.
- Beside the gate: the same plant at the share the sorted Naibbe lists measure here, as it may differ from .094.
- "Supported" in a gate check means the full rule in one reading: S at p <= .005 and D at p <= .01.

## Order of work

1. `t889_order.py gate`: reads the manuscript's paragraph line counts and sorted key counts only.
2. Commit this plan, the script and `gate.csv`.
3. `t889_order.py run`, only if all six checks pass.
