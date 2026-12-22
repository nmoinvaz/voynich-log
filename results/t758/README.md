# T758 · Word length or the change of strata

**Length explains part of the drop, and the change of strata explains
little of it.** On section by glyph-pair strata, adding length bins takes
the doubtful-mark odds from 5.00 to 1.85 (ZL) and from 6.05 to 2.30
(GC2a). Without length bins, section strata stay near T749's page
strata. Exploratory.

[Plan](plan.md) · [Synthetic controls](gate.md) · [All estimates and contributions](tables.md)

| Model | Strata | Length bins | Word list | ZL odds (95%) | GC2a odds (95%) |
|---|---|---|---|---:|---:|
| T749 | page by pair | no | own | 4.59 (3.64–5.96) | 6.50 (5.31–8.22) |
| (a) | section by pair | no | own | 5.00 (4.11–5.97) | 6.05 (5.21–7.06) |
| (b) | section by pair | yes | own | 1.85 (1.47–2.40) | 2.30 (1.88–2.86) |
| (c) | section by pair | yes | IT2a | 1.89 (1.48–2.42) | 2.23 (1.85–2.75) |

![Odds by model step](t758.svg)

## Verdict

(a)'s lower bound is above (b)'s point in both readings: 4.11 against
1.85 and 5.21 against 2.30. That is the frozen condition for "length
explains part".

Length's share of the log drop from T749 to (b) is 110% for ZL and 93%
for GC2a. ZL passes 100% because moving to section strata raised its
odds before length lowered them. These are point values with no
interval.

(c) is beside. IT2a's lexicon changes the odds little once length is
matched. (b) and (c) still sit above 1 in both readings.

| Control | ZL | GC2a | Required |
|---|---:|---:|---:|
| (a) planted 1.5 detected | 20/20 | 20/20 | 16/20 |
| (b) planted 1.5 detected | 20/20 | 19/20 | 16/20 |
| (c) planted 1.5 detected | 19/20 | 20/20 | 16/20 |

## Limit

Length bins also narrow what is compared. A gap counts only where its
stratum holds both common and never-seen joins. This table was added
after the result.

| Gaps in comparable strata | (a) | (b) |
|---|---:|---:|
| ZL common (of 1,124) | 1,121 | 882 |
| ZL never (of 27,084) | 12,826 | 1,620 |
| GC2a common (of 1,929) | 1,926 | 1,533 |
| GC2a never (of 27,765) | 14,051 | 2,210 |

So (a) and (b) differ in the length match and also in which gaps carry
weight. This run does not separate the two. Scoring (a) on only the
gaps comparable under (b) would.

## Method

T749's gaps and doubtful marks, with T753's variants and T756's section
pooling, plant and Mantel–Haenszel estimate, all imported. Sections are
ZL's A, B or Other for both readings. Intervals are central percentiles
from 2,000 whole-page draws with Random(758).

(b)'s odds equal T756's. Its intervals differ in the second decimal
because T756 drew pages with another seed (1.49–2.37 and 1.87–2.86).

## Checks

- T756's gate and tables reproduced byte for byte with its own code
  before anything else ([log](reproduce.log)).
- (a)'s page-by-pair margins equal T749's. (b)'s and (c)'s support rows
  equal T753's. (b)'s 20 planted copies per reading equal T756's.
- T749's published odds are recomputed and checked.
- The plan and gates were committed before any new observed odds.

| Argument to `t758_run.sh gate` | Check it stops |
|---|---|
| `--mutate=order` | [Decision order](mutate_order.log) |
| `--mutate=edge` | [Intervals that share an endpoint](mutate_edge.log) |
| `--mutate=seed` | [This run's bootstrap seed](mutate_seed.log) |

## Reproduction

From the worktree root:

```sh
scripts/t758_run.sh reproduce
scripts/t758_run.sh gate | diff -u results/t758/gate.md -
scripts/t758_run.sh score | diff -u results/t758/tables.md -
python3 -s -B scripts/t758_graph.py
```
