# T1438: recount of T044 and T050

## Verdict: supported

All 60 deciding rows match to their last printed digit, under the reviewed code's conventions.
Both controls fail, as logged. See checks.csv. No failing case.

| Rows | Matched |
|---|---:|
| T044 report | 20 of 20 |
| T050 report, with its maximum and minimum | 20 of 20 |
| F044 and F045 | 18 of 18 |
| Control outcomes | 2 of 2 |

The match needs conventions that the reports and task rows do not state (unstated.csv). The
blind pass, committed first, matched none of the 38 distance rows in the two reports. Its controls also failed.

## Loader

T044's loader (scripts/repeat_screen.py) deletes letters inside `{...}`. It is unchanged since
it was committed, so the rows are judged under it. The braces_kept column of checks.csv
gives the same parse with those letters kept, as the shared reader has done since T155.
vx.lines itself was not run.

| Value | Braces deleted | Braces kept |
|---|---:|---:|
| Voynich B halves | 0.0040 | 0.0044 |
| T044 A vs B, minimum | 0.0041 | 0.0040 |
| T044 A vs B, maximum | 0.0072 | 0.0073 |
| T050 A vs B | 0.0055 | 0.0056 |

The B row appears in both reports, so 5 rows differ. No call changes.

## What ran

Python 3.14.7, standard library, one process, nice 10. All exit 0.

    python3.14 -I -B scripts/t1438_recount.py > results/t1438/blind.json
    python3.14 -I -B scripts/t1438_reviewed.py results/t1438

Each was run twice with identical output (cmp). The reviewed code uses numpy; the recount uses
its own Jacobi eigenvalue routine and imports nothing from it. No draws are involved, so the
draw tolerance in plan.md was not used.

variants.csv changes one step at a time. All are unstated but the top-word count, a sensitivity
check. Both controls fail under every variant.

## Text slips

1. results/t044.md:3-9: the "half vs half" rows compare 5,500-word samples, not halves. Bible samples are words 0-5,500 and 30,000-35,500. Voynich B
   samples are its first and last 5,500 words.
2. findings.csv:45 (F044): "Latin-Italian same passage". The samples only overlap: Latin runs
   Genesis 1:1 to 14:7 and Italian 1:1 to 11:27.
3. findings.csv:45 (F044): "Bible halves of one language differ more than the same passage in
   two languages" holds only for some pairs. German same-language is 0.0096, below every
   cross pair except Latin-Italian (0.0084).
