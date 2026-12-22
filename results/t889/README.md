# T889: Are the recipe paragraphs in alphabetical order?

**Undecided.** Consecutive recipe heads open alike far more often than an exchange predicts. Their
line-2 openers lean the same way, and what the heads hold beyond that is between the rule's two bars
(D p .032 ZL, .024 IT2a; supported needs .01, explained-by-control more than .05).

This measures order only. No head was read and no crib sought.

## Result

| Reading | Count | Observed | Expected | p |
|---|---|---:|---:|---:|
| ZL3b | S, heads | 42 | 25.3 | .0004 |
| ZL3b | L, line-2 openers | 21 | 15.5 | |
| ZL3b | D | +11.2 | 0 | .032 |
| IT2a | S, heads | 41 | 24.4 | .0002 |
| IT2a | L, line-2 openers | 21 | 16.3 | |
| IT2a | D | +11.8 | 0 | .024 |

As a share of non-chance pairs, D is .042 / .043 (ZL / IT2a). That is about half what a sorted Latin
list under Naibbe gives here (.085 / .086), a strength the full rule finds only about 4 times in 10.

## Gate (committed in fc6ab35b, before any adjacency)

| Check, of the full rule | ZL3b | IT2a | Bar |
|---|---:|---:|---|
| Margin plant found, of 1,000 | 946 | 938 | >= 850 |
| Unsorted Naibbe list supported, of 1,000 | 2 | 2 | <= 30 |
| Timm pours supported, of 40 | 1 | 0 | <= 3 |

Timm heads alone pass p <= .005 in 20 of 40 pours per layout, so the placebo is needed.

The rule's plant share, .094, came from the pilot. The sorted lists here measure .085 / .086. At that
share the plant is found 904 / 872 times of 1,000 and lands on refuted 17 / 31 times.

## Beside, descriptive only

| Arm | ZL3b | IT2a |
|---|---|---|
| One-unit key, S against expected | 88 / 68.0 | 89 / 70.2 |
| One-unit key, D p | .103 | .156 |
| Line 2's second word as placebo, its count against expected | 21 / 24.6 | 24 / 24.8 |
| Line 2's second word as placebo, D p | .0009 | .0034 |
| Matches across page breaks, of 24 pairs | 3 (2.1 expected) | 3 (2.0 expected) |
| Herbal A page heads, S against expected (95) | 7 / 4.2 | 5 / 5.8 |

The second-word placebo shows no lean, and D would pass against it. The rule names line-2 openers, so
this does not change the verdict.

A supported order and a head-writing habit kept within a page would look alike here. The 24 pairs
across page breaks are too few to separate them.

## Run

    uv run --no-project --with numpy --with pandas --python 3.14 python -I -B \
        scripts/t889_order.py gate|run ~/Source/voynich-research

One process at nice 10; the gate takes about 2 minutes. All four CSVs are
byte-identical without `-I` under `PYTHONHASHSEED=4242`. A second parser gives the same S and L.

Files: `plan.md`, `gate.csv`, `result.csv`, `page_breaks.csv`, `verdict.csv`.
