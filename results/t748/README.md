# T748 · How far back can we trace ZL’s doubtful spaces?

**Undetermined.** Nine shared marks are documented before Claston.
The earliest public ZL file in the audit already has a comma at
every shared site whose line we can match. It dates to 2017, after
Claston's release. [Zandbergen reports](https://www.voynich.nu/transcr.html)
that the original LZ files were never published. We cannot tell
whether the remaining shared marks came from an independent reading
or whether one transcription influenced another.

[Plan](plan.md) · [Gate](gate.md) · [Sources, dates and hashes](sources.md) ·
[All tables](tables.md) · [Early marks](early.md) · [Every site](marks.csv) ·
[Locus matches and exceptions](loci.csv)

## Which marks can be dated?

The sample is fixed by [T744](../t744/README.md). Shared marks are
ZL3b commas also marked by GC2a at a common boundary. All marks include
the other ZL3b commas on the same lines, even at boundaries absent
from GC2a. The fractions use the full denominators, including sites
with no unique match. The known columns count sites we could compare.

| Edition | Shared commas | Shared known | All ZL commas | All known |
|---|---:|---:|---:|---:|
| 1998 interlinear union | 9/261 | 244 | 10/379 | 353 |
| ZL 1b, 2017 | 258/261 | 258 | 374/379 | 376 |
| ZL 1c, 2019 | 258/261 | 258 | 374/379 | 376 |
| ZL 1r, 2020 | 261/261 | 261 | 379/379 | 379 |
| ZL 2b, 2022 | 261/261 | 261 | 379/379 | 379 |
| ZL 3a, 2023 | 261/261 | 261 | 379/379 | 379 |

![Counts of shared marks by edition with unmatched sites shown separately](t748.svg)

The [1998 positives](early.md) come from Gabriel Landini (N) and
Jorge Stolfi (U). Landini supplies the shared site at f1r.8.
Stolfi supplies the other eight shared sites and one marked only
in ZL at f33v.10. Earlier editions repeat some of these sites.
The E6 Takahashi reading (H) aligns at 218 shared sites and supplies
no comma there. The Zandbergen reading (Z) aligns at none.

Of the shared sites, 3.45% have positive evidence before Claston,
below the 50% threshold. For the 90% compatibility criterion we
would need documented earlier absences in the ZL line of transmission.
A different reader using a period or joining the pieces cannot supply
that evidence. The later public editions cannot settle that chronology.

## Exceptions

No witness had an ambiguous sequence match. The two oldest ZL
editions have the same exceptions. All later ZL editions match
every selected site. The two documented period changes concern
ZL marks outside the shared set.

| ZL3b locus | Native offsets | Shared with GC | ZL 1b and 1c | ZL 1r onward |
|---|---|---|---|---|
| f14v.2 | 29, 35 | No | Period | Comma |
| f47r.9 | 4, 31 | Yes | Unmatched | Comma |
| f51v.12 | 16 | Yes | Unmatched | Comma |

## How to read the records

Each row of [marks.csv](marks.csv) identifies one ZL3b comma by locus
and number of native EVA units before it. Shared is one for a T744
joint mark. Each edition or contributor has one result per site.

| Code | Interpretation |
|---|---|
| C | Comma |
| P | Period |
| J | No cut |
| A | Multiple possible source positions |
| M | No exact match |

An edition takes the first available code in that order across readers.
A period can therefore coexist with a join in another reading.
[loci.csv](loci.csv) gives every witness's source locus and zero-based
start after @, or the reason a match was unavailable. An empty source
entry means no match. No transcription text is included.

The gate checked offsets and inventory before the historical comparison.
The first pass used the inherited numeric folio parser. A coverage check
found it omitted 160 named Rosettes records per ZL file. Including them
in the uniqueness search left the tables and both CSV files byte-identical.
A second check read the original interlinear lines at the recorded
locations and counted characters before literal commas. It used the
same locators and offsets and checked the folio independently.
All early positives passed. It does not retest missing records.

## Reproduce

Use T744's inputs and the files in [sources.md](sources.md). From the
worktree root with NumPy installed run

```sh
run_zl_audit() {
    OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 \
        nice -n 10 ~/Source/negative-mass/.venv/bin/python3 -I -B scripts/t748_marks.py \
        ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl "$@"
}
run_zl_audit gate | diff -u results/t748/gate.md -
run_zl_audit score | diff -u results/t748/tables.md -
git diff --exit-code HEAD -- results/t748/marks.csv results/t748/loci.csv
nice -n 10 python3 -I -B scripts/t748_verify.py ~/Source/voynich-log/dl | diff -u results/t748/early.md -
nice -n 10 python3 -I -B scripts/t748_graph.py
```

The gate, tables, site records and early positives reproduced exactly.
Every deliberate fault below stopped at its intended check.

| Command | Fault options |
|---|---|
| `run_zl_audit score` | `--mutate=offset`, `--mutate=duplicate`, `--mutate=threshold`, `--mutate=inventory`, `--mutate=gate` |
| `t748_verify.py` after the data path | `--mutate=comma` |
