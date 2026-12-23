# T1177 · T748 doubtful-space replay (#780)

**Supported.** Every generated T748 file matches byte for byte. No file
differs. The replay confirms [F844](../../findings.csv#L845). The source
of the agreement between ZL and Claston remains **undetermined**.

The early editions repeat some marks. Counting each locus and native
offset once leaves nine shared sites. The other early site, f33v.10
at offset 20, has a comma only in ZL among the two compared readings.
The earliest public ZL edition in this audit already contains every
shared mark we can locate in it. It postdates Claston. A missing match
cannot show that a previous ZL reader left a mark out.

## Full comparison

[Plan and inputs](plan.md) · [Original report](../t748/README.md) ·
[Commands](../../scripts/t1177_replay.sh) · [Checks](../../scripts/t1177_check.py)

Each link pair gives every value at the same line and column in both
files. The comparison covers the entire file, including all coordinates,
offsets, fractions, witness counts, revision counts and rounded shares.

| Original | Replay | Lines in both | Bytes in both | Differing bytes |
|---|---|---:|---:|---:|
| [Gate](../t748/gate.md) | [gate.md](replay/gate.md) | 9 | 260 | 0 |
| [Counts](../t748/tables.md) | [tables.md](replay/tables.md) | 98 | 5,539 | 0 |
| [Sites](../t748/marks.csv) | [marks.csv](replay/marks.csv) | 380 | 61,376 | 0 |
| [Loci](../t748/loci.csv) | [loci.csv](replay/loci.csv) | 15,891 | 371,869 | 0 |
| [Early locations](../t748/early.md) | [early.md](replay/early.md) | 19 | 720 | 0 |
| [Figure](../t748/t748.svg) | [t748.svg](replay/t748.svg) | 74 | 9,735 | 0 |

[Graph stdout](replay/graph.md) has no saved T748 counterpart.
All nine rows match the edition counts after subtracting commas from
known sites and known sites from the shared total. The checker also
recomputed all 75 count rows from the site records.

## Ledger and report

The ledger row is F844 at line 845 of `findings.csv` in
`f0db590f31e72434bfef1b1cb43dbcf2f11e50b6`. The edition cells give
commas over the full sample followed by the number of comparable sites
in parentheses. The two column pairs check T748's README lines
25–30 and F844 against replay tables lines 9 and 14–18.

| Edition | Shared recorded | Shared replay | All recorded | All replay |
|---|---:|---:|---:|---:|
| 1998 union | 9/261 (244) | 9/261 (244) | 10/379 (353) | 10/379 (353) |
| 1b, 2017 | 258/261 (258) | 258/261 (258) | 374/379 (376) | 374/379 (376) |
| 1c, 2019 | 258/261 (258) | 258/261 (258) | 374/379 (376) | 374/379 (376) |
| 1r, 2020 | 261/261 (261) | 261/261 (261) | 379/379 (379) | 379/379 (379) |
| 2b, 2022 | 261/261 (261) | 261/261 (261) | 379/379 (379) | 379/379 (379) |
| 3a, 2023 | 261/261 (261) | 261/261 (261) | 379/379 (379) | 379/379 (379) |

| Measure | Recorded | Replay | Evidence |
|---|---:|---:|---|
| Loci / common gaps / GC marks | 227 / 1,902 / 278 | 227 / 1,902 / 278 | gate.md L9 |
| Stolfi / Landini shared | 8 / 1 | 8 / 1 | early.md L5–19, distinct sites |
| Landini at f1r.8 | 31 | 31 | early.md L5, L7, L10 |
| E6-H shared commas / comparable | 0 / 218 | 0 / 218 | tables.md L75 |
| E6-Z comparable | 0 | 0 | tables.md L88 |
| Shared marks documented early | 3.45% | 3.45% | tables.md L9 |
| Separate / copying cutoffs | 50% / 90% | 50% / 90% | t748_marks.py L86–92 |
| Ambiguous matches | 0 | 0 | tables.md L9–88 |
| Periods at f14v.2, outside shared | 29, 35 | 29, 35 | marks.csv L22–23 |
| Missing at f47r.9, shared | 4, 31 | 4, 31 | marks.csv L75–76 |
| Missing at f51v.12, shared | 16 | 16 | marks.csv L80 |
| Periods changed to commas in 1r | 2 | 2 | tables.md L95 |
| Rosettes records per ZL file | 160 | 160 | Cached ZL headers and records |
| Decision | undetermined | undetermined | tables.md L3 |

The exceptions apply to 1b and 1c. All later ZL editions carry commas
at those offsets. The script supplies zero certified early ZL absences
at line 208 because it has no earlier complete ZL file to compare.

T748's plan, README and sources are written records. The manifest dates
and hashes are inputs. All nine digests matched. The ZL headers agree
with the manifest dates. The interlinear dates follow its directory
names. The audit did not redetermine the publication history or replay
the discarded parser mentioned in T748's README line 82.

## Execution

The [plan](plan.md) went up at `fc676815`. The first two starts stopped
before any historical comparison. Both missing dependencies came from
the same base. No T748 script or original output changed.

| Command or wrapper step | Exit | Outcome |
|---|---:|---|
| `nice -n 10 bash scripts/t1177_replay.sh` at `fc676815` | 1 | Missing T663 table at import |
| Same at `f11a3ac1` | 1 | Missing T442 mapping in gate |
| Same at `f868a6e7` | 0 | Full replay in a fresh directory |
| `run_zl_audit gate` | 0 | Fixtures, hashes and inventory passed |
| `run_zl_audit score --mutate=offset` | 1 | Expected native offset error |
| `run_zl_audit score --mutate=duplicate` | 1 | Expected multiple matches error |
| `run_zl_audit score --mutate=threshold` | 1 | Expected cutoffs error |
| `run_zl_audit score --mutate=inventory` | 1 | Expected frozen inventory error |
| `run_zl_audit score --mutate=gate` | 1 | Expected frozen gate error |
| `run_zl_audit score` | 0 | Counts and CSVs generated |
| `python3 -I -B scripts/t748_verify.py "$dl"` | 0 | Source commas verified |
| Same with `--mutate=comma` | 1 | Expected source comma error |
| `python3 -I -B scripts/t748_graph.py` | 0 | SVG and graph table generated |
| `cmp` on each pair above | 0 | All identical |
| `git diff --exit-code HEAD -- scripts/t748*.py results/t748` | 0 | Originals intact |
| `nice -n 10 python3 -I -B scripts/t1177_check.py` | 0 | Counts, graph, early sites and exceptions passed |
| `rg -c '^<fRos[^>]*\.' ~/Source/voynich-log/dl/t748_zl/ZL*.txt` | 0 | Rosettes counts agree |
