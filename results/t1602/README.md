# T1602: Zattera's four sequences within one hand

**Verdict: undecided.** Neither within-hand contrast has at least 3 quires in both sections.
Pharmaceutical sits in two quires (O, S) and Biological in one (M). This follows from the page
headers alone, and `plan.md` said so before any feature was computed.

The test therefore does not say whether Zattera's separation holds within a hand.

## Deciding values

| Value | Observed | Bar | Result |
|---|---:|---|---|
| Positive control, A against B, balanced accuracy | 93.9% | at least 85% | pass |
| Hand 1, Herbal A pages / quires | 19 / 6 | at least 8 / 3 | met |
| Hand 1, Pharmaceutical pages / quires | 15 / 2 | at least 8 / 3 | **too few quires** |
| Hand 2, Herbal B pages / quires | 16 / 4 | at least 8 / 3 | met |
| Hand 2, Biological pages / quires | 19 / 1 | at least 8 / 3 | **too few quires** |

The positive control used 108 pages in 13 quires. It got 33 of 37 A pages and 70 of 71 B pages.
The misses are f8r, f23r, f31v, f58r and f58v.

## Non-deciding values

### Hand 1 on the other reading

If "fewer than 3 quires" counts the whole contrast, hand 1 has 7 and can be scored. This changes no
verdict, because hand 2 cannot be scored on either reading: with quire M held out there is no
Biological page to build a centroid from.

| Value | Observed | Bar beside it |
|---|---:|---|
| Balanced accuracy | 79.5% | at least 70% |
| Herbal A recall | 15 of 19 | none |
| Pharmaceutical recall | 12 of 15 | none |
| p against 1,000 shuffles (0 at or above) | .001 | below .01 |
| Shuffles, mean / 99th percentile / maximum | 49.2% / 72.8% / 76.8% | none |

![Hand 1 accuracy against its label shuffles](hand1_null.svg)

Read this as a lead, not a result:

* The shuffles ignore quires, while the real Pharmaceutical label covers only two. The p is likely
  too small.
* Each Pharmaceutical page is scored from a single training quire.
* Section and quire are tied together, so drift between quires would look the same as a section
  difference.

### Five sections, all hands

| Section | Recall |
|---|---:|
| Herbal A | 13 of 19 |
| Herbal B | 8 of 20 |
| Pharmaceutical | 13 of 15 |
| Biological | 0 of 19 |
| Recipes | 0 of 25 |

| Measure | Value |
|---|---:|
| Accuracy | 34.7% (34 of 98) |
| Balanced accuracy | 39.0% |
| Largest section alone | 25.5% |
| Zattera's decision tree | 92% |

These two accuracies are **not comparable**:

* Leave-one-quire-out removes every Biological page's class when quire M is held out.
* It leaves 23 of the 25 Recipes pages (quire T) with a centroid built from f58r and f58v alone,
  which are in language A.
* Zattera used a decision tree on token percentages over 178 pages, with no 100-word floor. The
  paper describes no held-out split.

## What the plan got wrong

* It gave 80.6% (79 of 98) as the highest reachable five-section accuracy, allowing only for
  Biological. Recipes is almost as tied to one quire, so the real ceiling is well below that.
* The "3 quires" condition can be read per section (used here) or per contrast. Both give an
  undecided verdict, as above.

## For a follow-up

A rule that can decide this needs a split that does not remove a whole section, such as holding out
one bifolio. That is a new test with its own rule. It was not tried here.

## Commands

Run from the repository root with Python 3.14. Every step exited 0.

| Command | Exit |
|---|---:|
| `nice -n 10 python3.14 -B -s scripts/t1602_selftest.py` | 0 |
| `nice -n 10 python3.14 -B -s scripts/t1602_survey.py > results/t1602/survey.txt` | 0 |
| `nice -n 10 python3.14 -B -s scripts/t1602_control.py > results/t1602/control.txt` | 0 |
| `nice -n 10 python3.14 -B -s scripts/t1602_score.py > results/t1602/score.txt` | 0 |
| `nice -n 10 python3.14 -B -s scripts/t1602_graph.py` | 0 |
| `nice -n 10 python3.14 -B -s scripts/t1602_run.py` | 0 |

`t1602_run.py` runs the other five under `PYTHONHASHSEED` 0 to 4 and compares the output bytes. All
five were identical (`run.txt`). The graph names the machine, so its bytes differ elsewhere.
