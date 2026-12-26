# T1837: change table groups only for each line's first word

Issue #1445. Plan: `plan.md`. Full tables: `t1837.md`.

**Verdict: mixed.** Taking only each line's first word from the next table group keeps the opening tie that T1833 got.
It gets back T535's edge coupling and missed traits in B. In A, edge coupling is 11% under T535's, and the bar allowed
10%.

The verdict judges the issue's hypothesis about our own scribe. It says nothing about the manuscript.

![Opening MI z and edge coupling for T535, T1833 arm (a) and this scribe](t1837.svg)

## Deciding values

Medians over held-out seeds 700 to 704.

| Currier | Value | This scribe | Bar | Holds |
|---|---|---:|---:|---|
| B | H1: opening MI z | 4.43 | at least 2 | yes |
| B | H2: edge MI excess | .1859 | at least .1724 | yes |
| B | H2: traits missed | 1 | at most 2 | yes |
| A | H1: opening MI z | 2.69 | at least 2 | yes |
| A | H2: edge MI excess | .0853 | at least .0866 | **no** |
| A | H2: traits missed | 3 | at most 3 | yes |

## Beside T535 and arm (a)

Arm (a) is T1833's scribe, which writes every word of a line from the group. MS is the manuscript.

| Measure | MS B | T535 B | (a) B | First word B | MS A | T535 A | (a) A | First word A |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Traits missed (of 12) | - | 1 | 4 | 1 | - | 2 | 7 | 3 |
| Edge MI excess | .225 | .192 | .033 | .186 | .119 | .096 | .021 | .085 |
| Opening MI z, inside paragraphs | 11.6 | -0.7 | 4.3 | 4.4 | 15.3 | 0.5 | 2.5 | 2.7 |
| Opening MI z, line 1 to line 2 | 0.4 | -1.4 | -2.2 | -2.3 | 0.9 | -1.9 | -2.2 | -1.9 |
| Types per 10k tokens | 2,307 | 3,033 | 2,916 | 3,272 | 2,966 | 3,143 | 3,086 | 3,420 |
| Near-repeat excess | +29.4% | +27.4% | +39.6% | +36.1% | +24.9% | +37.0% | +41.6% | +39.5% |
| Same-opening O/E | .77 | .97 | .96 | .95 | .48 | 1.01 | .97 | 1.00 |
| o>q O/E | 1.78 | 1.04 | 1.11 | 1.11 | 2.02 | 0.95 | 1.31 | 1.12 |
| q>ch O/E | 3.45 | 1.03 | 0.97 | 1.09 | 2.62 | 0.99 | 1.07 | 1.31 |
| q>sh O/E | 2.99 | 0.96 | 1.77 | 1.31 | 1.61 | 1.12 | 1.63 | 1.64 |
| d>q O/E | 1.74 | 0.97 | 0.94 | 0.90 | 1.43 | 1.18 | 1.17 | 0.97 |
| Gallows after gallows O/E | .55 | .89 | .69 | .63 | .30 | .90 | .80 | .81 |
| Letters read by the fixed key | - | 99.45% | 98.98% | 99.40% | - | 99.40% | 98.84% | 99.28% |

- **Opening tie.** It is as strong as arm (a)'s, and far under the manuscript's. In A two of five seeds are under 2 (1.95
  and 1.67). All five B seeds are over 2.
- **Edge traits.** Line reset and R are back at T535's level in B. In A, edge coupling and R miss their bands in four of
  five seeds.
- **Word types.** Types per 10k tokens rose above T535's and moved further from the manuscript, in both languages. B
  already missed this trait with T535, so the miss count does not show it.
- **Near repeats.** A misses this trait in all five seeds, and B in two.
- **Lines 1 to 2.** Openings stay untied, as in the manuscript.
- **Reading.** One fixed key reads at least 99.17% of letters in every text.

The causes of the A edge loss and of the extra word types were not measured.

## Controls

Run at seed 700, before any text of this scribe.

| # | Control | B | A | Pass |
|---|---|---|---|---|
| 1 | No word takes the group: equals T535 | texts identical, 17/17 values | texts identical, 17/17 values | yes |
| 2 | Every word takes the group: equals arm (a) | texts identical, 17/17 values | texts identical, 17/17 values | yes |
| 3 | Arm (a) with lines shuffled: mean absolute MI z, at most 2 | 0.78 (3.4 unshuffled) | 0.64 (3.0 unshuffled) | yes |
| 4 | T535 with words shuffled: edge MI excess, at most .01 | .0046 (.189 unshuffled) | .0036 (.096 unshuffled) | yes |

## Choices and limits

- **Verdict or not.** The brief calls this a build task with no verdict, and also asks for a verdict under the plan's rule.

  | Reading | Result |
  |---|---|
  | Build task | Built; controls pass; no verdict |
  | The plan's rule | Mixed |

- **The A edge bar is close.** The value is .0853 against .0866. The plan set the bar at .9 of T535's median without
  reference to seed spread. T535's own A seeds run from .093 to .102. The bar was not changed.
- **Fusion.** A piece fused onto a line's first word is written from the group, being part of that word. The other
  reading, the group for the first piece only, was not run.
- T535 and arm (a) were not rerun at seeds 701 to 704. Their values are read from `results/t1833/t1833.json`.

## Commands

Each Python run with `nice -n 10` and at most 2 processes. REPO is `~/Source/voynich-research`, BIBLES
`~/Source/voynich-log/dl/bible`, DL `~/Source/voynich-log/dl`, WORK a folder outside the repository.

| Command | Exit |
|---|---|
| `PYTHONHASHSEED=0 python3.14 -P -s -B scripts/t1837_scribe.py REPO BIBLES WORK DL results/t1837 DL control` | 0 |
| `sh scripts/t1837_twice.sh WORK`: `run` at PYTHONHASHSEED 0, then 1 | 0, 0; 22 of 22 outputs identical |
| `python3.14 -B scripts/t1837_graph.py` | 0 |
