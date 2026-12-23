# T1449: recount of T118 (F115) and T121 (F118)

**Verdict: supported.** All 41 deciding rows pass under the reviewed code's conventions and
the logged-time loader (`{...}` letters deleted). T118 is verse-like, the hymn control
passes and T121 stays undecided. No failing rows.

The blind first pass did not match everywhere. The matches depend on steps the report and
task rows leave out (`unstated.csv`).

## Values

Own seeds, reviewed conventions. "Code seeds" replays the reviewed seeds.

| Value | Logged | Recount | Code seeds |
|---|---:|---:|---:|
| Macer verse first / last info | 1.2 / 1.1% | 1.25 / 1.12% | no draws |
| Macer cuts first / last info | 0.1 / 0.1% | 0.06 / 0.07% | no draws |
| Macer verse kept | -1% | 1.5% | -1.1% |
| Macer cuts kept | 126% | 106% | 126.4% |
| Hymns pairs, shuffled | 22, 1.7 | 22, 1.90 | 22, 1.67 |
| Voynich A pairs, shuffled, p | 1, 0.5, .327 | 1, 0.41, .327 | 1, 0.46, .327 |
| Voynich B pairs, shuffled, p | 0, 0.1, 1.000 | 0, 0.17, 1.000 | 0, 0.13, 1.000 |

Line and pair counts match exactly: 2,269 and 2,192; 1,746 and 1,687.

Committed loader (braces kept), code seeds. T118 does not read the Voynich.

| Text | Pairs | Shuffled | Ratio | p |
|---|---:|---:|---:|---:|
| Voynich A | 1 | 0.35 | 2.86 | .267 |
| Voynich B | 0 | 0.11 | 0.00 | 1.000 |

## Blind first pass (`blind.json`)

| Value | Logged | Blind | Cause |
|---|---:|---:|---|
| Verse first info | 1.2% | 1.5% | no j/i, v/u folding |
| Verse kept | -1% | 2.6% | other draws |
| Cuts kept | 126% | 109% | other draws |
| Hymns pairs, shuffled | 22, 1.7 | 23, 3.73 | verse lines only, all line lengths |
| Voynich A pairs | 1 | 0 | kept `cho@165;` at f54r.11 as `cho`; the reviewed loader drops it |
| Voynich B lines | 2,467 | 2,478 | rosette pages included |

## Caveats

- The kept shares rest on one subsample and 5 shuffles. Over 40 seeds at that setting the
  cut-line value has sd 19 points and the verse value 1.3. "126%" carries no more than
  "about 100%". The call does not change.
- The tolerance for kept follows `plan.md`: verse 6.0 points, cuts about 56. It is wide for
  the cuts. No call rests on the cuts.
- 10 of the hymn control's 22 pairs involve a heading or menu entry matched with another
  heading or with a hymn's first line. They are not refrains. With verse lines only the
  control has 18 pairs against 2.37 (p .010) and still passes (`sensitivity.json`).

## Text slips

- `results/t117_122.md:31` and `findings.csv:119`: the "hymns" control's 391 lines include 49
  headings, notes and menu lines, and 10 of its 22 pairs come from them.
- `results/t117_122.md:27` and `tasks.csv:122`: the count uses only lines of 3 or more words.
  Neither says so.
- `findings.csv:116`: "Macer's edge info is half the Voynich's" holds against A (2.5 / 2.1%).
  Against B's first-symbol 3.9% it is under a third.

## Runs

    nice -n 10 python3.14 -I -B scripts/t1449_blind.py > results/t1449/blind.json      exit 0
    nice -n 10 python3.14 -I -B scripts/t1449_recount.py results/t1449/run1            exit 0
    nice -n 10 python3.14 -I -B scripts/t1449_recount.py results/t1449/run2            exit 0
    nice -n 10 python3.14 -I -B scripts/t1449_sensitivity.py > results/t1449/sensitivity.json  exit 0

`run1` and `run2` are byte-identical (`cmp`). `checks.csv` is a copy of `run1/checks.csv`.
Macer text is read from the voynich-research checkout, hymns and ZL3b from `dl/`.

## Independence

The blind pass was committed before `t117_122.py` or its direct imports were opened. Before
it, a search of `scripts/*.py` for the Macer file printed single matching lines from other
scripts, including two from `datatypes_screen.py`, which `vx.py` imports. They named
`vers.tsv`. The logged values were known from the task text, and the cut paragraph size was
chosen from the logged pair count.
