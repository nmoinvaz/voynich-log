## T1564: independent recount of T325 (#1167)

**Verdict: refuted**, on one number in F323. Every value in results/t325.md reproduces, and so do
both gates and the control-failed call.

### Failing case

findings.csv:324, F323 key numbers: "nw->nw 10 per text". This holds for the Currier A negatives
only. Each B negative has 5 odd nw->nw cells.

| negative | A, T325 log | A, recount | B, T325 log | B, replay | B, recount | B tolerance |
|---|---:|---:|---:|---:|---:|---:|
| neg1 | 10 | 11 | 5 | 5 | 5 | 3.10 |
| neg2 | 10 | 10 | 5 | 5 | 4 | 4.73 |
| neg3 | 10 | 10 | 5 | 5 | 4 | 4.73 |

T325's own logs show the 5: results/t325_neg1_neg2.jsonl:66 and :148, results/t325_neg3.jsonl:66.
The wording should be "nw->nw 10 per A text, 5 per B text". The 78 total, the gates and the call
do not change. 45 of the 78 odd cells are nw->nw.

### What reproduces

1360 checks in checks.csv: 1357 pass, 3 fail (the rows above).

A replay with T325's seeds gives 1175 of 1178 printed numbers to the last digit. The other 3 are
the rows above.

Odd cells per text, A / B. "Recount" is T325's conventions with new draws, seed 0.

| text | T325 | replay | recount | blind |
|---|---:|---:|---:|---:|
| Voynich | 59 / 107 | 59 / 107 | 60 / 110 | 57 / 125 |
| Latin | 46 / 65 | 46 / 65 | 47 / 65 | 47 / 57 |
| planted | 78 / 126 | 78 / 126 | 78 / 129 | 72 / 111 |
| linestyle | 24 / 23 | 24 / 23 | 21 / 20 | 9 / 16 |
| six negatives | 78 | 78 | 72 | 49 |

The blind pass used my own reading of the report. It also ends control-failed (49 odd cells,
3 allowed). It does not decide the verdict.

### Plan amendment

plan.md was amended after the blind counts were pushed, after T325's code was read and after a
replay had printed its odd-cell counts. It adds the spread over text draws to the standard error
of planted, negative and linestyle values.

Without the amendment, 10 of 25 z values on those texts would also fail. They are rhyme and margin
z of the negatives and one linestyle row. All match to the printed digit in the replay. The verdict
is refuted either way.

### A check changed after seeing results

The first check run asked only whether each cell type F323 names without a number appeared at
seed 0. "line-start endings" failed: 0 cells at seed 0, 2 in the replay. The four such rows now
compare a count with T325's log, under the odd-count tolerance, and all pass.

Line-start endings are a thin part of F323's stated cause: 2 of 78 cells in T325's log, 0 at
seed 0. The cause itself is not a number and is not tested here.

### Unstated steps

Judged under T325's convention. Each effect is the change when that one step is turned off, with
T325's seeds, on odd-cell counts and planted z. Every variant ends control-failed. The table shows the
main changes; unstated.csv has all of them.

| step | T325's code | other reading | effect | where |
|---|---|---|---|---|
| rosettes | fRos left out | kept | Voynich B 107 -> 108, Latin B 65 -> 70, negatives 78 -> 74 | t130_133.py:15 |
| tilde | `<~>` joins words | splits | Voynich B 107 -> 111, planted 204 -> 211 | t130_133.py:19 |
| paragraph | starts at `<%>`, `@` locus or new page; `<$>` ignored | `<%>` to `<$>` | Voynich B 107 -> 108, negatives 78 -> 76 | t325_oddity_screen.py:30 |
| uppercase | words with capitals dropped | lower-cased | none | t130_133.py:20 |
| hplace | first, second, middle, last | no second | Voynich B 107 -> 122, negatives 78 -> 66 | t325_oddity_screen.py:36 |
| lineclass | first, last, other | first or not | Voynich B 107 -> 120, Latin B 65 -> 72 | t325_oddity_screen.py:37 |
| vplace | line index capped at 4 | exact | Voynich A 59 -> 56, negatives 78 -> 69 | t325_oddity_screen.py:53 |
| rankfrom | same rank from the second word | from the first | negatives 78 -> 77, linestyle 47 -> 51 | t325_oddity_screen.py:57 |
| rankkey | stratum adds rank capped at 5 and last-word flag | rank only | negatives 78 -> 80, planted 204 -> 206 | t325_oddity_screen.py:57 |
| selfpair | only the first word itself is barred | whole first line barred | Voynich A 59 -> 58, planted 204 -> 203 | t325_oddity_screen.py:90 |
| singletons | one-pair strata skipped | not skipped | none | t325_oddity_screen.py:74 |
| lencap | length capped at 7 | uncapped | Voynich B 107 -> 106, Latin B 65 -> 63 | t325_oddity_screen.py:59 |
| nwcap | words per line capped at 14 | uncapped | Voynich A 59 -> 58, negatives 78 -> 75 | t325_oddity_screen.py:47 |
| latinfold | v as u, j as i, tags as spaces | plain a-z | Latin B 65 -> 68 | t223_solver3.py:20 |
| latinstart | Latin B from word 60,000 | word 0 | Latin B 65 -> 63 | t325_oddity_screen.py:218 |
| latinletters | single letters | ch and sh as one | none | t325_oddity_screen.py:168 |
| planted | swaps the last glyph, among six commonest finals | swaps whole words | planted 204 -> 170 | t325_oddity_screen.py:145 |
| negative | shuffle within paragraph, place and line class | within paragraph | negatives 78 -> 58 | t325_oddity_screen.py:124 |
| linestyle | middle words of each line | first, middle, last places in the paragraph | linestyle 47 -> 23 | t325_oddity_screen.py:134 |

The loader T325 imports has one commit, dated 2026-12-19, and keeps letters inside braces. The
committed loader is the logged one.

### Text slips

- results/t325.md:3, printed by scripts/t325_oddity_screen.py:180:
  - the list of line pairings leaves out start to start two lines down;
  - "word in the same column" is the same rank, counted from the second word;
  - the vertical null leaves out that place is capped at 4 and that same-rank pairs also match
    rank and a last-word flag;
  - the caps on length (7) and words per line (14) are not stated;
  - "no self pairs": a line's end can still draw that line's own first word.
- findings.csv:324: "nw->nw 10 per text", see above.

### Independence

Read before the counts were pushed: results/t325.md, results/t323.md, the T325 and T323 rows,
F323, and the headers of ZL3b-n.txt and dl/pliny.

A search of findings.csv for `T325` also printed F325, F353, F366, F891, F1425 and F1447. F1425
names three T325 conventions: a line may draw its own first word, `<~>` joins words, fRos is left
out. My notes from earlier tasks also say the shared loader does the last two. The blind pass did
none of the three.

T325 imports mx.py, vx.py, anomaly_map.py, t130_133.py and t223_solver3.py. I had read mx.py,
vx.py and `zl_lines` in t130_133.py in earlier tasks. I had not read t325_oddity_screen.py or any
t323 script. The blind pass has its own loader and imports none of these.

### Commands

The issue names surface-laptop-4 and Python 3.10. This ran on the Mac mini with python3.14, as the
coordinator asked. `DL` is ~/Source/voynich-log/dl. Python runs used `-I -B` at `nice -n 10`.

| command | exit |
|---|---:|
| `sh scripts/t1564_blind_run.sh DL results/t1564/blind` | 0 |
| `sh scripts/t1564_run.sh DL results/t1564/code` | 0 |
| `sh scripts/t1564_run.sh DL <scratch>/run2` | 0 |
| `diff -rq results/t1564/code <scratch>/run2` | 0 |
| `python3.14 -I -B scripts/t1564_check.py .` (twice) | 0 |
| `cmp` of the two checks.csv and the two check.log | 0 |
| `python3.14 -I -B scripts/t1564_effects.py . DL <scratch>/effects` | 0 |

The blind seed-0 outputs were also identical byte for byte after the code was extended for the
second stage.
