# T1444 plan: recount of T671 (coordinate-list test), issue #1047

Frozen once pushed. Later conventions are listed in the README as fitted.

## Setup

- Machine surface-laptop-4, Python 3.10.0 standard library, 1 process, below-normal priority.
- Data: `dl/ivtff/ZL3b-n.txt` in the main checkout. Its SHA-256 goes in the output.
- Ledger main at 9420c8e1; solver 73d38a1c (built, not used here).
- Files: `scripts/t1444_*`, `results/t1444/`. No decoding of the manuscript.

## What I read before the blind pass

`scripts/coords_result.md`, the T671 row in `tasks.csv`, F749 in `findings.csv`, issue #1047,
the T655 comments on #264 and the first lines of the ZL file. Not `scripts/coords.py` or its imports.

## Order

1. Push this plan.
2. Blind pass with the defaults below, plus one-step variants. Commit and push its counts.
3. Read `coords.py` and its imports. Adopt its convention for every unstated step. Rerun and judge.

## Blind defaults and variants

| Step | Default | Variants |
|---|---|---|
| Loci | paragraph loci (type P) | all loci |
| Page | IVTFF page | |
| Line | one locus line | |
| Word break | `.`, `,`, `<->`, `<~>` | comma joins |
| `[a:b]` | first reading | |
| `{...}` | letters kept | letters deleted (before T796) |
| Unreadable word | drop words with a non a-z character | keep them |
| Sample | first 12,000 tokens in file order, for T1, T2 and T3 | full stream |
| Same-word rate at lag k | pairs (i, i+k) inside one page | across page ends |
| Page shuffle | words shuffled inside each page | |
| Line overlap | mean Jaccard of line pairs on one page, 1 apart over 6+ apart | shared / smaller set |

## Draws

- Own page-shuffle: 2,000 draws, seed `t1444`. The judged value is observed rate / mean drawn rate.
- The exact expectation is computed in rationals and reported beside every lag.

## Deciding rows and tolerances

Target values are the printed Voynich row. Macer and gazetteer values are taken as printed.

| Id | Quantity | Target | Match rule |
|---|---|---|---|
| L2-L10 | ratio at lags 2 to 10 | 1.41 1.27 1.38 1.21 1.27 1.18 1.08 1.12 1.25 | \|own - target\| <= 4 sqrt(SEt² + SEo²) + 0.005 |
| MAX | highest ratio over lags 2 to 10, and its lag | 1.41 at lag 2 | lag equal; value by the rule above |
| N | tokens in the sample | 12,000 | exact |
| TYPES | types seen 5+ times | 391 | exact |
| SHARE | token share of those types | 66.8% | \|own - target\| <= 0.05 points |
| OVL | line overlap, 1 apart over 6+ apart | 1.22 | \|own - target\| <= 0.005; the draw rule if the target samples pairs |

- SEo = observed / mean² × sd(drawn rates) / sqrt(2000).
- SEt = SEo × sqrt(2000 / target draws), with the draw count `coords.py` actually ran.

## The call (deciding)

- C1: no lag from 2 to 10 is >= 2 and >= 1.5x both neighbors (lag 10 is tested against lag 9 alone if the code has no lag 11).
- C2: own types and own share are each nearer the printed Macer value than the printed gazetteer value.
- C3: own overlap ratio is nearer Macer's 1.18 than the gazetteer's 1.57.

Lag 1 is reported and does not decide (the rule covers lags 2 to 10).

## Verdict

- supported: every deciding row matches and C1-C3 hold.
- refuted: a deciding row or a call fails under the adopted reading, with a concrete case.
- undecided: a check cannot run.

If the logged values reproduce only with the loader as it ran when T671 was logged, that loader is
judged and the committed loader's values are reported beside it.
