# T760 · Does a paragraph's first gallows follow the previous one's?

**No in Currier B, where the two heads are independent. Currier A cannot
be tested this way.** In B, consecutive paragraph heads share a class 1.04
times as often as an exchange within the page gives (161 against 154.3,
p .37, interval 0.97–1.13). IT2a gives the same call.

[Plan](plan.md) · [Gate](gate.md) · [All tables](tables.md)

| Reading | Language | Pairs | O | E | O/E (95%) | p | Gate | Call |
|---|---|---:|---:|---:|---:|---:|---|---|
| ZL | A | 120 | 28 | 27.8 | 1.01 (0.83–1.18) | 1.00 | untestable | untestable |
| ZL | B | 393 | 161 | 154.3 | 1.04 (0.97–1.13) | .37 | 20/20 | independent |
| IT2a, beside | A | 136 | 29 | 30.2 | 0.96 (0.80–1.14) | .79 | 20/20 | mixed |
| IT2a, beside | B | 409 | 163 | 158.6 | 1.03 (0.95–1.11) | .58 | 20/20 | independent |

![Observed over expected same-class pairs](t760.svg)

## Why A is untestable

Exchanging heads within a page changes nothing on a page with two
paragraphs, and 50 of ZL A's 82 pages with a pair have two. The largest
count any exchange can reach is 1.29 times E, so 1.3 cannot be planted. On
the 17 pages where the exchange can change the count, 1.3 is detected 7
times in 20.

IT2a A passes the gate as frozen, but only just. Its ceiling is 1.36, and
on its 18 movable pages the plant is detected 8 times in 20. Read its
"mixed" as weak.

## Beside

No subset of ZL departs from expectation.

| Subset | A: O/E | p | B: O/E | p |
|---|---:|---:|---:|---:|
| Recto pages | 1.11 | .54 | 1.01 | .98 |
| Verso pages | 0.88 | .42 | 1.08 | .23 |
| First to second head | 0.98 | 1.00 | 0.84 | .22 |
| Later heads only | 1.14 | .71 | 1.03 | .50 |

A page's first head differs from later ones. In A, p opens 40% of first
paragraphs and 25% of later ones. In B, p is close (51% and 55%), but k
opens 15% and 5%. The later-heads row is free of this position effect.

| ZL heads | p | t | k | f | other gallows | non-gallows |
|---|---:|---:|---:|---:|---:|---:|
| A first | 40% | 18% | 19% | 7% | 7% | 8% |
| A later | 25% | 28% | 19% | 8% | 5% | 15% |
| B first | 51% | 20% | 15% | 5% | 4% | 6% |
| B later | 55% | 23% | 5% | 3% | 1% | 13% |

The [6 by 6 transition tables](tables.md) are uncorrected over 36 cells.
In B, k is followed by t 11 times against 6.0 expected, and t by k twice
against 6.0. IT2a shows the same on the same pages. This was not tested.

## Limits

- The test is about one class of heads following another. In A it has
  little room to move, whatever the scribe did.
- The rosettes page (fRos) is left out, because the loader's page pattern
  skips it. With it, B reads 1.04 and is still independent. Added after
  the result.
- Pages such as f85r2 and f86v3 hold separate blocks around a diagram.
  They count as consecutive paragraphs, as their marks say.

## Method

Paragraphs are split at `<%>` marks with T418a's code, and bench gallows
are named from T658's table. A head is the first glyph of the paragraph's
first word. Bench gallows and ZL's ornate gallows codes form "other
gallows". E is exact. p comes from 10,000 exchanges within the page and
the interval from 2,000 page draws, both with Random(760).

T328's line loader is not used. It drops words that hold a rare-glyph
code, which is 16 of ZL A's 234 paragraph heads and 7 of B's 475. Work
that reads heads through it, such as T413d and T418, took the second word
for the first on those lines.

## Checks

- The plan, then the gate, were committed before any observed count.
- The gate was amended before scoring to say what happens when 1.3 is out
  of reach.
- A second, separate parser gives the same pairs, O and E for ZL A and
  both IT2a groups. For ZL B it matches the table with fRos.

| Argument to `t760_run.sh gate` | Check it stops |
|---|---|
| `--mutate=class` | [Head classes](mutate_class.log) |
| `--mutate=expect` | [Exact expectation](mutate_expect.log) |
| `--mutate=plant` | [Planted excess](mutate_plant.log) |

## Reproduction

From the worktree root:

```sh
scripts/t760_run.sh gate | diff -u results/t760/gate.md -
scripts/t760_run.sh score | diff -u results/t760/tables.md -
python3 -s -B scripts/t760_graph.py
```
