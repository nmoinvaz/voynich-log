# T1012 · independent recount of T950

**Supported.** Every T950 count reproduces exactly, under the frozen [plan defaults](plan.md) and under the reviewed reader.

| Count | T950 | Recount |
|---|---:|---:|
| Shared P keys | 4,118 | 4,118 |
| Plain pairs | 4,051 | 4,051 |
| Coverage | 98.37% | 98.37% |
| Plain letter differences | 0 | 0 |
| Equal letters with moved cuts | 0 | 0 |
| Matching with each `?` as one letter | 0 | 0 |
| Matching only with `?` deleted, equal / unequal token counts | 62 / 5 | 62 / 5 |
| Unresolved | 0 | 0 |
| `?` marks on the 67 lines | 129 | 129 |
| Lines where length difference equals mark count | 67 | 67 |
| Unequal lines where IT2a has one more token | 5 | 5 |

There are no unmatched keys or empty streams.
The 67 lines are in [cases.csv](cases.csv) with file and line.
[checks.csv](checks.csv) has no failing case.

## Unstated steps

Each convention below is the reviewed code's (`t442_ivtff.py`, `t442a_survey.ploci`, `t950_gate.py`).
"Plan" marks a step that `results/t950/plan.md` states but the README and the #553 rule do not.

| Step | Convention taken | Stated in | Other reading |
|---|---|---|---|
| P records | page `f\d+[rv]\d?`, line type starting `P` | plan, partly | keeping fRos changes nothing |
| `<->`, `<~>` | token break | plan | **joining moves cuts on 613 plain pairs and makes the split 43 / 24** |
| `,` | token break | plan | none on P lines |
| `[a:b]` | first reading | plan | none on P lines |
| `{..}` | matched braces removed, contents kept | plan | none on P lines |
| Comments and `<...>` tags | all removed | plan, partly | no count moves |
| Whitespace in a token | removed | unstated | no count moves |
| `'`, `@nnn;` | kept, so nonplain | unstated | none on P lines |
| A token of only `?` | counts as a token | unstated | **counting after deleting `?` gives 67 / 0, not 62 / 5** |
| Deletion class | `?` takes zero or one letter and one-each fails | plan | same 67 lines also match with every `?` dropped |

The plan defaults differed from the reader on three points: unpaired braces, unknown tags and inner whitespace.
No count moves between the two ([unstated.csv](unstated.csv)).

The zero moved cuts depends on the drawing-gap step.
IT2a-n has 779 gap marks on P lines and VT0e-n has none.
First case under the joined reading: f101r.8 (`IT2a-n.txt:4204`, `VT0e-n.txt:4193`).

The 62 / 5 split depends on the token step.
Each of the five unequal lines has one IT2a token made only of `?`.

## How independent

The plan and the [first-pass recount](../../scripts/t1012_recount.py) (commit 4ec2fd2d) were pushed before any T950 or T442 script or CSV was read.
That pass matched every count.
I had read `results/t950/plan.md`, which the T950 README links, so the steps marked "Plan" are not blind choices.

[compare.csv](compare.csv) then matches all rows of T950's `census.csv`, `exceptions.csv`, `summary.csv`, `lengths.csv` and `call.csv`.
A control with one altered cell is found.

Not checked: T950's gate, its T442a reproduction and word breaks after deleting `?`.

## Replay

Python 3.10 standard library, one process, below-normal priority.

```sh
DATA="$HOME/Source/voynich-log/dl/ivtff"
python3 -I -B scripts/t1012_recount.py "$DATA" results/t1012
python3 -I -B scripts/t1012_compare.py "$DATA" results/t950 results/t1012
```
