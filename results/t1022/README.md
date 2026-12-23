# T1022 · Recount of T1007

**Supported.** An independent recount reproduces T1007's informative pages, cells and counts
exactly in ZL3b and IT2a, with E to 2 decimals and p to 4. The full-sample top, middle and
bottom counts match too. All 36 checks pass under the reviewed reader's convention.

| Reading | Pages | Cells | Marked | Outer | Expected | Cutoff | Upper p |
|---|---:|---:|---:|---:|---:|---:|---:|
| ZL3b | 33 | 42 | 56 | 35 | 25.91 | 33 | .00666 |
| IT2a | 25 | 29 | 37 | 23 | 17.42 | 23 | .03482 |

| Reading | Sample | Pages | Cells | Top | Middle | Bottom | All |
|---|---|---:|---:|---:|---:|---:|---:|
| ZL3b | Full | 162 | 798 | 20/831 | 25/1,904 | 20/831 | 65/3,566 |
| ZL3b | Informative | 33 | 42 | 19/154 | 21/345 | 16/115 | 56/614 |
| IT2a | Full | 162 | 815 | 12/831 | 15/1,903 | 15/831 | 42/3,565 |
| IT2a | Informative | 25 | 29 | 12/79 | 14/173 | 11/57 | 37/309 |

## Acceptance

| Criterion | Verdict | Number |
|---|---|---|
| Informative pages, cells, marked lines, X exact | pass | 33, 42, 56, 35 and 25, 29, 37, 23 |
| E to 2 decimals | pass | 25.91, 17.42 |
| p to 4 decimals | pass | .0067, .0348 (5 decimals also match) |
| Full-sample pages, cells and band counts exact | pass | tables above |
| plan.md committed before any check | pass | cceddbb9 |
| checks.csv with failing cases as file:line | pass | one first-pass failure, none reviewed |
| Two runs byte-identical | pass | 7 CSV files |

## First-pass difference

The first pass dropped `'` and found 797 ZL3b full-sample cells against 798. The reviewed
reader keeps `'` as a unit, which lengthens three lines across a band boundary:
`ZL3b-n.txt:1187`, `ZL3b-n.txt:2152` and `ZL3b-n.txt:4832`. No informative count changes.

## Unstated steps

Effects are from [sweep.csv](sweep.csv), one change at a time.

| Step | Reviewed convention, used here | Effect of another reading |
|---|---|---|
| `'` in ZL3b | a unit of its own | dropped: full cells 797 |
| `<$>` | anywhere in the record | at the end only: none |
| Blanks inside text | ignored | counted: none |
| Nonempty line | at least one unit after cleaning | any text: none |
| Locus line | `<page.n,[@+*=~&/!]?TYPE>`, P when TYPE starts with P | not varied |
| `[a:b]` and braces | first alternative, then comments and `<@..>` tags removed, braces dropped | not varied |
| High code | `@ddd;` is one unit | not varied |
| Informative pages | pages with at least one informative cell | not varied |
| Full cells | every stratum, fixed ones included | not varied |
| Pilot digest | `repr` of a list of (key, a, b, d), end bit as int | other forms tried miss |

## How independent

- The first pass (365b8f93) was pushed before any T442 or T1007 script or table was opened.
  It matched 35 of 36 checks and the IT2a pilot digest.
- The claimed numbers were known from the start. Dropping `'` came from a habit of an
  earlier recount.
- `t442_ivtff.py`, `t1007_gate.py` and `t1007_score.py` were read afterwards. The `'`
  convention is fitted, not independent confirmation.
- With it, both pilot digests match, and all 1,613 rows of T1007's `cells.csv` agree
  ([compare.csv](compare.csv)). Both controls (marks dropped, quarter widened) are detected.
- Source file hashes equal those in T1007's `hashes.csv`.
- The gate and plants were not rerun.

## Files and replay

- [checks.csv](checks.csv): claimed against recomputed.
- [cells.csv](cells.csv): every stratum. [marked.csv](marked.csv): every flagged line as file:line.
- [digests.csv](digests.csv): pilot SHA-256 under four `repr` forms.

Python 3.10.0, standard library, one process, below-normal priority. Both exit 0.

```sh
python -I -B scripts/t1022_recount.py "$DATA/ivtff" results/t1022
python -I -B scripts/t1022_compare.py "$DATA/ivtff" results/t1007 results/t1022
```
