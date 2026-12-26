# T1833: a cipher scribe who changes tables at each line

Issue #1441. A build task, so there is no verdict. Plan: `plan.md`. Full tables: `t1833.md`.

Arm (a), where one fixed key reads every line, ties line openings more than T535 does (opening MI z 4.3 in B and 2.5 in
A), but far less than the manuscript (11.6 and 15.3). It loses T535's edge coupling, and misses 4 of 12 traits in B and
7 in A, against T535's 1 and 2. Arm (b) is void: its line-state reader read 98.94% of one text, under the 99% bar.

The order, chosen on B seeds 690 to 692, is `beta3+gamma2|beta1+gamma1|alpha+beta2` (G = 3). No finalist had a median of
2 or fewer missed traits there.

![Traits missed and opening MI z for T535 and the two arms](t1833.svg)

## Held-out seeds 700 to 704

Medians over five seeds. MS is the manuscript.

| Measure | MS B | T535 B | (a) B | (b) B, void | MS A | T535 A | (a) A | (b) A, void |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Traits missed (of 12) | - | 1 | 4 | 6 | - | 2 | 7 | 7 |
| Edge MI excess | .225 | .192 | .033 | .036 | .119 | .096 | .021 | .028 |
| Echo peak | +.059 | +.020 | +.013 | +.036 | +.031 | +.002 | +.010 | +.045 |
| Same-opening O/E | .77 | .97 | .96 | .95 | .48 | 1.01 | .97 | .91 |
| Opening MI z, inside paragraphs | 11.6 | -0.7 | 4.3 | 7.5 | 15.3 | 0.5 | 2.5 | 6.9 |
| Same word twice O/E | .89 | .66 | .54 | .55 | .94 | .65 | .61 | .60 |
| o>q O/E | 1.78 | 1.04 | 1.11 | 1.27 | 2.02 | 0.95 | 1.31 | 1.33 |
| q>ch O/E | 3.45 | 1.03 | 0.97 | 1.33 | 2.62 | 0.99 | 1.07 | 1.28 |
| q>sh O/E | 2.99 | 0.96 | 1.77 | 1.99 | 1.61 | 1.12 | 1.63 | 1.78 |
| d>q O/E | 1.74 | 0.97 | 0.94 | 0.93 | 1.43 | 1.18 | 1.17 | 1.11 |
| Gallows after gallows O/E | .55 | .89 | .69 | .64 | .30 | .90 | .80 | .76 |
| Opening MI z, line 1 to line 2 | 0.4 | -1.4 | -2.2 | -1.7 | 0.9 | -1.9 | -2.2 | -1.9 |
| Letters read by the fixed key | - | 99.45% | 98.98% | 45.18% | - | 99.40% | 98.84% | 44.04% |

- **Openings.** The cycle raises opening MI but does not make a line avoid the previous line's opening: same-opening O/E
  stays at .96 and .97.
- **Pairs.** In arm (a), q>sh rises most (1.77 in B, 1.63 in A). q>ch stays near 1, against 3.45 and 2.62 in the
  manuscript.
- **Lines 1 to 2.** Openings stay untied for every writer, T535 included, as in the manuscript.
- **Edge traits.** Inside a group the chart applies only when the group holds the table it names. This is the likely
  reason the edge traits fail. The share of chart choices lost was not measured.

## Controls

| # | Control | Result | Pass |
|---|---|---|---|
| 1 | Harness reproduces T535 at seed 610, as amended | texts identical; all 16 values per language equal under the old sum | yes |
| 2 | One group of all six tables is T535 | texts identical | yes |
| 3 | T586 statistics on the manuscript | counts equal, each E within its error, gallows .30 and .55 | yes |
| 4 | Lines shuffled within pages | pair O/E .98 to 1.01; mean absolute MI z under .8 | yes |
| 5 | Arm (b) line-state reader, at least 99% in every text | 98.94% to 99.48%; one text of ten under 99% | **no** |
| 6 | Arm (b) fixed key on lines with k > 0, under 50% | 9.11% to 9.48% | yes |
| 7 | T535 at seeds 700 to 704 equals T549's values | all ten equal | yes |

## What went wrong

**Control 1 failed as first written** (`controls_first.md`). Both texts matched T535 byte for byte. One value of 16
differed, drift's rho: .062269 now against .062235 committed (B), .175347 against .175287 (A). `7977b73d` sorted the
page-distance sum after T535 committed its values. The amended control compares under the old sum. All scoring,
T535's baseline included, uses current code.

**Control 5's bar was set too high.** The bar of 99% did not allow for what the reader loses anyway.

| Reading | Arm (b) |
|---|---|
| The plan, applied as written | Void |
| Line state costs nothing beyond grouping: the line-state reader reads at least as much as arm (a)'s fixed key at the same language and seed, in all ten | Readable |

The bar was not changed. Arm (a)'s fixed key reads under 99% in 6 of its 10 texts.

**Why arm (a) reads less than T535.** The reader is T535's, unchanged. Its table priors are those of a scribe without
groups. `readback.md` counts the words it misses: 2% in arm (a) against 1% for T535. Every missed word had its true
letters among its possible readings, so the reader chose wrongly and the scribe did not miswrite. That the priors
cause the extra misses was not tested.

## Choices the issue left open

- No Naibbe table writes gallows-headed words. The scribe sets one gallows before each paragraph's first word, and it
  carries no letter.
- A pair with no spelling in the group is drawn from all six tables. This never happened with the chosen order.
- A small group's deck may never deal a pair it can spell. One of the group's spellings is then drawn uniformly. This
  happened at most 6 times in a text.
- T586 needs numpy, which the plan rules out. Its counting is redone here, and control 3 checks it.
- T549's "repeat-from-above" is reported as "same word twice", which is what its code computes.
- The brief named `results/t535/README.md`, `t549` and `t586`. They do not exist. `t535.md`, `t549.md`, `t586.md` and the
  plans beside them were used.
- Smoke tests at fit seed 690 printed read-back shares and opening O/E for three arbitrary groupings before the
  amendments. No order or bar was taken from them.

## Commands

Each with `nice -n 10`, at most 2 processes. REPO is `~/Source/voynich-research`, BIBLES `~/Source/voynich-log/dl/bible`,
DL and SLOTDL `~/Source/voynich-log/dl`, WORK a folder outside the repository.

| Command | Exit |
|---|---|
| `PYTHONHASHSEED=0 python3.14 -P -s -B scripts/t1833_scribe.py REPO BIBLES WORK DL results/t1833 SLOTDL control`, first run | 1 (control 1) |
| The same, after the amendment | 0 |
| The same with `fit` | 0 |
| `sh scripts/t1833_twice.sh WORK`, first try | 1 (WORK missing, after the first pass had exited 0) |
| The same, after creating WORK: `run` at PYTHONHASHSEED 0, then 1 | 0, 0; 42 of 42 outputs identical |
| `PYTHONHASHSEED=0 python3.14 -P -s -B scripts/t1833_readback.py REPO BIBLES WORK DL results/t1833 SLOTDL` | 0 |
| `python3.14 -B scripts/t1833_graph.py` | 0 |

Between the fit and the held-out run, only the report's text changed in `t1833_scribe.py`.
