# T1257: independent recount of T660 (#860)

**supported.** All 108 exact values and all 18 p values in `results/t660` return from a separate standard-library
recount. The blind pass matched them all before any T660 script was read. No decoding was attempted.

One clause of the issue's hypothesis is wrong as worded. It says A within has 10 observed "in all three readings".
IT2a has 11, as `results/t660/t660.md:10` prints and F1180 already records. Its O/E .599 is 11/18.360.

## Gallows line below a gallows line, inside paragraphs

| Section | Pool | Reading | O | E | O/E | p (T660) | p (recount) | 3 s.e. |
|---|---|---|---:|---:|---:|---:|---:|---:|
| A | type | ZL3b | 10 | 17.883 | 0.559 | 0.00250 | 0.00396 | 0.00400 |
| A | type | IT2a | 11 | 18.360 | 0.599 | 0.00500 | 0.00535 | 0.00466 |
| A | type | GC2a | 10 | 18.562 | 0.539 | 0.00200 | 0.00182 | 0.00244 |
| B | type | ZL3b | 52 | 49.657 | 1.047 | 0.73913 | 0.74168 | 0.02935 |
| B | type | IT2a | 51 | 50.508 | 1.010 | 0.59270 | 0.59633 | 0.03290 |
| B | type | GC2a | 51 | 46.818 | 1.089 | 0.85907 | 0.86067 | 0.02322 |
| A | page | ZL3b | 10 | 18.586 | 0.538 | 0.00450 | 0.00242 | 0.00294 |
| A | page | IT2a | 11 | 20.114 | 0.547 | 0.00100 | 0.00127 | 0.00187 |
| A | page | GC2a | 10 | 20.141 | 0.497 | 0.00050 | 0.00052 | 0.00034 |

"p (recount)" is the expected 2,000-draw p from 40,000 draws, as `plan.md` defines it. The nine other p values
(B across, both pools, and B within by page) also match; see `checks.csv`. That file has no failing row.

The exact values are line-pairs, O, E and O/E of both pool tables, the text-size table, the movable shares, the word
identities (.918 of 19,719; .914 of 18,299) and the GC token count (36,663, 685 lost).

## Unstated steps

T660's plan takes its reader and roles from T636, T637 and T442. These are the conventions taken, and how many of the
108 exact values fail under the alternative.

| Convention taken | From | Alternative | Exact failing |
|---|---|---|---:|
| Only `f<n>r/v` pages, so fRos is skipped | `lines_from` | all pages | 32 |
| A paragraph starts at `<%>`, an `@` locator or a page change | `lines_from`, t325 `build` | `<%>` and page only | 38 |
| A line with no readable word is dropped with its paragraph start | `lines_from` | start passes on | 0 |
| `<->` splits words | `lines_from` | joins | 4 |
| `<~>` is removed as a tag, joining two words | `lines_from` | splits | 0 |
| A word with an apostrophe is unreadable | `lines_from` | apostrophe dropped | 14 |
| ZL and IT2a words are `[a-z]+` | `lines_from` | anything without `?` | 18 |
| Whitespace inside a GC word is removed before conversion | t442 `render` | kept | 0 |
| Roles in the order only, first, last, second, middle | T636 plan, `t636_roles` | second before last | 38 |
| Kept lines are consecutive even across a dropped line | t586 `pairs` | no pair over a drop | 10 |
| Benched gallows (ckh cth cph cfh) are gallows | t586 `GAL` | k t p f only | 59 |

A within stays at 10, 11 and 10 observed under every alternative but the last, which gives 9, 9 and 9
(O/E .524, .517, .508). `unstated.csv` has the A within values for each.

## How independent

- Blind: no T660 or T636 script had been read or run when `blind/` was committed (97fc3a9b).
- Not blind to the reader: my `scripts/t1197_recount.py` (recount of T637) and my notes on T637 and T651 hold
  conventions fitted to the reviewed T632 and T637 readers. The matching reader is therefore not a fresh confirmation
  of those conventions. The roles, pools, pairs, E and draws were written from the plans.
- The issue lists T660's files and F739 as sources. They do not define the roles, pools or reader, and
  `results/t660` has no README. I also read the plans of T636, T637, T442, T632 and T635 and `t636/tables.md`, as
  `plan.md` lists.
- After the commit, the reviewed code changed no number: `run/values.csv` equals `blind/values.csv`. The one
  convention that differed (GC whitespace) has no effect.
- `scripts/t1257_vs_t660.py` compares kept lines with the reader T660 imports: 12,067 lines, none differing in page,
  paragraph start, first word or gallows flag (`vs_reviewed.txt`). It is a diagnostic, outside the judged recount,
  and ran on Python 3.14 because the reviewed import chain does not parse on 3.10.

Not rebuilt: T660's planted-shortage calibrations and its T636 reproduction rows. The issue's rule does not list
them; T1094 replayed them.

## Run

From the repository root, Python 3.10.0, one process at below-normal priority, about 5 minutes per run.

```sh
python3 -I -B scripts/t1257_recount.py DL . results/t1257/run
python3 -I -B scripts/t1257_compare.py . results/t1257/run
python3 -I -B scripts/t1257_compare.py . results/t1257/run --negative
mv results/t1257/run/checks.csv results/t1257/checks.csv
python3 -B scripts/t1257_toggles.py DL . results/t1257
py -3.14 -I -B scripts/t1257_vs_t660.py DL . results/t1257/run RESEARCH
```

All exit 0. Two runs give byte-identical `values.csv`, `lines.csv` and `checks.csv`. The negative control shifts
every published value and fails all 126. `lines.csv` lists every kept line with its role, flag and file line.
