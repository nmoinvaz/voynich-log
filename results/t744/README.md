# T744 · Do ZL and GC2a flag the same gap?

**Untestable by the registered rule.** The [power check](gate.md)
recovered 13 of 20 planted effects at 1.30 times expectation. It
needed 16. All estimates here are descriptive, including the large
overlap and the comparison with IT2a.

[Plan](plan.md) · [All overlap and IT2a tables](tables.md) · [Native source audit](audit.md)

## Agreement within a line

Among shared boundaries on lines where both readers marked at least
one, ZL flagged 93.88% of the gaps GC2a flagged. Independently moving
each reader's marks among the shared gaps of the same line predicts
21.50%. Keeping only lines with identical sets of cuts gives a similar
ratio. A and B use ZL page labels. The pooled sample includes other pages.

| Sample | Lines | Both / GC marked | Expected joint marks | Ratio | 95% page interval |
|---|---:|---:|---:|---:|---:|
| All | 227 | 261/278 | 59.76 | 4.37 | 4.10–4.70 |
| A | 65 | 75/79 | 18.81 | 3.99 | 3.57–4.51 |
| B | 160 | 184/195 | 40.03 | 4.60 | 4.26–5.03 |
| Identical cuts, all | 109 | 126/135 | 30.41 | 4.14 | 3.80–4.58 |

![Observed against expected overlap at shared and identical boundaries](t744.svg)

The exact expectation sums the products of each line's two mark counts
divided by its shared gap count. The mean of 10,000 exchanges was 59.77.
The [selection table](gate.md#selection) starts with ZL paragraph loci,
checks fully readable matching glyph sequences with no drawing breaks,
then requires common boundaries and marks. This selects for agreement
on glyphs. The percentages do not estimate agreement across the manuscript.

## Did the conversion introduce these commas?

**All 261 shared marks already appear as commas in Claston's original
v101 file.** The [archive guide](https://www.voynich.nu/data/000_README.txt)
identifies [voyn_101.txt](https://www.voynich.nu/data/voyn_101.txt) as
the unmodified source and describes changes to locus definitions and
ordering in GC2a. The GC2a header spells the source name `voyn101.txt`.
We checked the bytes of the file named by the guide.

T744 reads the [T442 native file](../t442/sources.md) via T681.
The T442 parser reads commas directly. The glyph conversion used by
T637 converts token contents while T681 retains the native separators.
The audit reverses IVTFF high-byte notation, looks for each uninterrupted
native sequence anywhere within an original line after stripping spaces,
then checks separator positions in native units. This permits renumbered
or split lines without using the marks to identify the match.

| Check on selected loci | Confirmed | Unresolved |
|---|---:|---:|
| Unique original sequence | 227 | 0 |
| All GC2a separators | 2,064 | 0 |
| All GC2a commas | 414 | 0 |
| Commas shared with ZL | 261 | 0 |

The larger count includes boundaries present only in GC2a. The
[exception list](audit.md#exceptions) is empty. This excludes an
explanation in which IVTFF conversion introduced the shared commas
into GC2a. It leaves open whether ZL used information from GC, whether
the readers used similar conventions, and how wide the gaps are on the
page. The audit was requested after scoring and left the sample fixed.

Fetched 2026-12-22. The original stays outside Git in
`~/Source/voynich-log/dl/t744_gc/voyn_101.txt`.
SHA-256 is `f278a451d873c520f7ab509c4af12152698a1d3efd2353924e177a565c17ba7e`.

## What IT2a does at the same locations

IT2a joins about half of the doubly marked gaps and very few unmarked
ones. Of the 185 aligned lines, 183 have both kinds of gap. Each row
compares with gaps neither reader marked on those same lines. The
first two groups include shared marks.

| Marked by | IT joins | IT joins at unmarked gaps | Page MH odds ratio | 95% page interval |
|---|---:|---:|---:|---:|
| ZL | 127/295 | 6/1,227 | 140.42 | 63.62–671.83 |
| GC2a | 112/232 | 6/1,227 | 163.94 | 70.25–1,173.00 |
| Both | 111/218 | 6/1,210 | 163.68 | 69.85–1,163.96 |

Counting extra IT cuts within the neighboring spans as well as joins
gives 111/218 against 13/1,210 for the doubly marked comparison.
The [IT2a table](tables.md#it2a) gives both definitions, sections and
identical-cut checks. Few joins among unmarked gaps make the odds
ratios imprecise. Some section intervals extend to infinity.

All intervals use percentile endpoints of 2,000 whole-page bootstrap
draws. A first IT2a run inherited seed 735. The saved run restarts at
744 as planned. Only IT2a interval endpoints changed. The overlap and
gate results were unchanged.

## Reproduce

Use the T735 inputs and the original file above. From the worktree root run

```sh
run_shared_gaps() {
    local script="$1"
    shift
    OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 \
        nice -n 10 ~/Source/negative-mass/.venv/bin/python3 -I -B "scripts/t744_$script.py" \
        ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl "$@"
}
run_shared_gaps shared gate | diff -u results/t744/gate.md -
run_shared_gaps shared score | diff -u results/t744/tables.md -
run_shared_gaps source | diff -u results/t744/audit.md -
nice -n 10 python3 -I -B scripts/t744_graph.py
```

The score requires an exact match to the frozen gate. The following
deliberate faults each stopped at the intended check.

| Arguments to `run_shared_gaps` | Check |
|---|---|
| `shared score --mutate=mass` | Enumeration of mark placements |
| `shared score --mutate=page` | Page resampling |
| `shared score --mutate=tie` | Interval endpoint at one |
| `shared score --mutate=gate` | Frozen gate text |
| `source --mutate=offset` | Native high-byte offset |
