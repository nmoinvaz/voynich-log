# T734 · Joining uncertain GC spaces brings the ending ratio close to ZL

**Spacing explains 7b under the [exploratory rule](plan.md).** In section A
the GC mean fell from 0.0783 to 0.0500 with every doubtful space joined.
The latter was below the 0.062 agreement line and 0.074 paired standard
errors above ZL. Joining only the marked cuts inside the identified
GC divisions left A just above the line, although within one paired SE.
Only the full join in A decides. B shows a similar reduction.

| Section | Reading | Mean R | SE | GC minus ZL | Paired SE | Distance (SE) |
|---|---|---:|---:|---:|---:|---:|
| A | ZL | 0.0489 | 0.0133 | | | |
| A | GC original | 0.0783 | 0.0157 | +0.0294 | 0.0199 | +1.475 |
| A | GC selective | 0.0628 | 0.0143 | +0.0139 | 0.0140 | +0.994 |
| A | GC all | 0.0500 | 0.0184 | +0.0011 | 0.0150 | +0.074 |
| B | ZL | 0.0494 | 0.0085 | | | |
| B | GC original | 0.0690 | 0.0075 | +0.0196 | 0.0094 | +2.077 |
| B | GC selective | 0.0577 | 0.0078 | +0.0083 | 0.0090 | +0.917 |
| B | GC all | 0.0481 | 0.0068 | −0.0013 | 0.0087 | −0.146 |

![One paired jackknife SE on either side of each GC minus ZL difference](t734.svg)

[Estimates and sample audit](tables.md) · [Original readings](control.md)
· [All historical scores](panel.md) · [T728's marked divisions](../t728/README.md)

The result shows how strongly the statistic depends on a transcription
choice. It cannot establish which spaces the scribe intended. GC's
conversion used ZL and IT references. These readings share pages, and
the analysis follows earlier results on the same text.

## The rest of the panel

[All 44 scored T646 rows](panel.md) were rerun with every GC comma
joined. This includes tests that use word position, readable endpoints
or word counts indirectly. As in T646, line items L2–L4 were assigned
elsewhere. The archived [script outputs](all/) preserve their original
headings. In these runs GC replaces the file the scripts call ZL.
Rows with failed controls are untestable, even if the scripts print
a value.

The [T646 row verdict](panel.md#t646-row-rule) stays **in doubt**.
The joined reading replicates 36 of the 40 testable rows.
Row 7b now replicates in the original single-seed test. Row 10c
instead crosses the contradiction threshold. The label closing share
stays at 0.925 to printed precision. The matched running-text comparison
changes when groups join. The label sample changes too.

| GC reading | Label words | Share closing | Matched text | Matched 99% interval |
|---|---:|---:|---:|---|
| [Original](../t646/gc/t409.md) | 936 | 0.925 | 0.932 | 0.909 to 0.952 |
| [Joined](all/t409/t409.md) | 895 | 0.925 | 0.949 | 0.928 to 0.966 |

Row 1b returns to the ZL grid choices in A and B after joining.
This does not resolve the uncertainty in the earlier grid comparison.

The [T327 negative controls](panel.md#t327-controls) had four flagged
cells after joining, above the allowed three. Both planted effects were
recovered in A and B. The shared control failure makes 2a, 2b and 4c
untestable. [Row 4a](all/t380/t380.md) remains untestable. The planted
Latin all-pair z was 6.2, required to fall below 4.0. [Row 11a](all/t434a/t434a.md)
now passes the five greedy filling controls, recovering the result on
line breaks. The original script withheld its GC estimate after one
control missed. [Row 4f](all/t407/t407.md) gets weaker because the
interval for similar words on the same line now excludes zero but the
point estimate remains below the contradiction threshold.

## Samples and joins

Keep T646's pooled GC conversion, paragraph lines, page assignments and
drawing-gap flags. In each section use every line that retains a readable
word. In the **all** reading join every chain linked by commas. In
**only**, join marked cuts between parts of a single ZL word on T722's
exact-glyph lines. This includes T713's original two-way divisions and
the three- and four-way divisions in T722's complex class. A marked gap
next to an unmarked gap is joined on its own. Keep periods and drawing
breaks. Lines outside the exact-glyph subset remain in both samples.

Use T711's grouping on glyphs parsed within each piece. A group containing
one unreadable piece is omitted as a whole. The [sample audit](tables.md#t369-samples)
compares this with writing the groups as EVA and then parsing them.
Re-parsing the readable groups created no new compound glyphs in A or B.
The two forms of the all-joined input agree line for line. Joining can
still change the sample of glyphs because a whole group can be lost.
All retained lines survived. The full joins removed 65 readable glyphs
in A and 104 in B through unreadable groups. The selective joins lost none.

## What counts as close

T369's R divides excess information between neighboring endings by excess
information within words. It drops identical and one-edit neighbor pairs.
The null shuffles partners within pages. Fit the word division anew for each
reading and each omitted block. Use the mean of ten seeds, 368 through 377,
as in [T646's exploratory check](../t646/exploratory.md).

Group pages in first-seen order from the three original readings, deleting
every twentieth page in turn. For each deletion compute R with seed 368.
Use T646's jackknife standard error on those twenty values for each reading
and on the paired differences for distance from ZL. The graph bars are one
paired SE. They condition on the transcription and choices of word division.
The single-seed T369 value in the tables comes from its original program.
That program consumes one random stream through A and its controls before B.

Only the all-joined A mean decides. It must be strictly below 0.062 and at
most one paired SE from ZL. The threshold comes from the earlier
[T646 report](../t646/README.md). The historical single-seed panel applies
the original script's own controls instead. The panel's call and the
exploratory distance rule answer different questions.

## Checks

Both T369 reports reproduced byte for byte. T646's means, ranges, reading
SEs and paired standardized differences reproduced at published precision.
An initial check incorrectly compared B with a freshly seeded T369 run.
That stopped the first gate before any joined result. Replaying the full
historical sequence recovered both sections. The T728 inventory matched
before scoring, and the archived panel regenerated T646's entire table.
A fresh run reproduced the full 7b table byte for byte.
The panel summary reproduced from the saved score inputs.
The [7b control](control.md) and [archived panel check](archive.md) were
committed before computing joined scores.

| Script | Deliberate error | Check |
|---|---|---|
| t734_joined.py | `--mutate=chain` | Comma-linked pieces |
| t734_joined.py | `--mutate=mask` | Selective marked cuts |
| t734_joined.py | `--mutate=pair` | Matched page deletions |
| t734_joined.py | `--mutate=edge` | Agreement cutoff |
| t734_panel.py | `--mutate=archive` | Byte comparison of the original table |
| t734_panel.py | `--mutate=control` | T327 control status |

## Reproduction

Run from the worktree root using the T646 data and NumPy.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
run_gc_script() {
  local script="$1"
  shift
  nice -n 10 ~/Source/negative-mass/.venv/bin/python3 -I -B "scripts/$script" \
    ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl "$@"
}
nice -n 10 python3 -I -B scripts/t734_panel.py control | diff -u results/t734/archive.md -
run_gc_script t734_joined.py --control | diff -u results/t734/control.md -
run_gc_script t734_joined.py | diff -u results/t734/tables.md -
run_gc_script t734_rows.py all
nice -n 10 python3 -I -B scripts/t734_panel.py all | diff -u results/t734/panel.md -
nice -n 10 python3 -I -B scripts/t734_graph.py
```

The worker skips completed jobs. The final tree keeps only the files read
by the scorer and each job's `done` marker. The worker accepts job names
after `all` to resume any subset serially. Each script starts with a fresh
interpreter at the same process priority. To repeat all historical jobs,
use a fresh checkout of the final branch. Before the commands above, run

```sh
mv results/t734/all results/t734/all-saved
```

The comparison with `panel.md` then uses the newly generated files.
The runner trims trailing whitespace from the saved reports. This left
all original scores and calls unchanged in the joined run.
