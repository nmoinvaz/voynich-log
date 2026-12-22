# T893 · Independent recount of T886's paragraph-foot starts

**Supported.** Every stated number of T886 (73 pages, 28 variable, 33 single-reader starts of 221, X 19
against 10.64, exact upper p .000785) and its insertion table follow from its stated rule. The loader,
sets and exact convolution were rewritten from plan.md and README.md and T784's stated rule. T886's
code was read only after the recount. No check failed. No Monte Carlo draw bears on the verdict.

| Quantity | T886 | Recount |
|---|---:|---:|
| T784 eligible pages ZL3b / IT2a | 131 / 136 | 131 / 136 |
| T784 adjacent pairs ZL3b / IT2a | 251 / 282 | 251 / 282 |
| T885 last-short ZL3b / IT2a | 33 / 49 | 33 / 49 |
| Eligible in both; identical ordered P keys | 131; 131 | 131; 131 |
| Pages with at least two union starts after the first P line | 73 | 73 |
| Variable pages (0 < k < n) | 28 | 28 |
| Union starts; single-reader | 221; 33 | 221; 33 |
| X; null mean | 19; 10.64 | 19; 10.6444 (479/45) |
| Exact upper p | .000785 | .000784930 (two exact routes agree) |
| Insertions ZL merge / drop; IT merge / drop | 16 / 1; 2 / 0 | 16 / 1; 2 / 0 |
| ZL short closings before to after | 14 to 29 | 14 to 29 |
| IT short closings before to after | 26 to 27 | 26 to 27 |
| ZL minus IT gap, points | −16.44 to +2.74 | −16.44 to +2.74 |
| ZL insertions leaving a one-line closing paragraph | 12 of 17 | 12 of 17 |

Also equal: both T885 margin hashes, T886's margin hash (e7c67c31…), margins.csv page by page,
repairs.csv page by page (line, kind, lengths before and after), f84v.46 as the one drop (lengths 2 4 14 21
to 2 4 14 21 6), and T886's control numbers: cutoff 16, null .025109, fourfold .935621, and the seeded
calls 5 and 186 (Random(886), integer weights over the product of C(n,k)). Those calls depend on the seed,
but the gate bounds hold with probability above .9999 on any seed.

## Code read after the recount (scripts/t886_gate.py, t886_score.py)

No divergence from the stated rule.

* First and last union start follow file order of a dict (`t886_gate.py:65`, `:82`). Line numbers ascend in file order, so
  this equals ordering by line.
* The merge/drop call is the open state of the lines before the inserted start (`t886_gate.py:90`). The insert flag restarts a paragraph (`:34`).
  My builder does the same.
* The P filter is `[@+*=&-](P\w)` (`:53`); mine took every locus whose type starts with P. Equal on both files.
* fRos (non-numeric, only in ZL3b) is outside both T784 eligible sets. No mismatch traces to it.

## Exploratory, not part of the rule

Single-reader starts are 28 IT-only and 5 ZL-only. Of the 19 pages counted in X, 17 are starts ZL left unmarked and 2 are starts IT left unmarked.
Forty of the 73 pages hold just two union starts. There the last start is single-reader on 10 of the 11 variable pages. On the 33 pages
with three or more starts, X is 9 against 5.14 (exact p .036). The first union start gives X 6 (p .985).
The foot excess is real in the count but about half of it comes from two-start pages, where first and last are the
only candidates ([position_exploratory.csv](position_exploratory.csv)).

## Files

plan.md, checks.csv (34 checks), recount_pages.csv, recount_repairs.csv, recount.json, controls_recount.csv,
position_exploratory.csv. Scripts: scripts/t893_load.py, t893_recount.py, t893_controls.py, t893_position.py.

```sh
cd ~/v/vr
nice -n 10 python3 -I -B -u ~/w496/scripts/t893_recount.py ~/w496/dl/ivtff ~/w496/results/t893 ~/w496/results/t886
nice -n 10 python3 -I -B ~/w496/scripts/t893_controls.py ~/w496/results/t893/recount_pages.csv ~/w496/results/t893
nice -n 10 python3 -I -B ~/w496/scripts/t893_position.py ~/w496/results/t893/recount_pages.csv ~/w496/results/t893
```
The first script also writes checks_part1.csv (checks C01 to C29); checks.csv adds C30 to C33 by hand.
