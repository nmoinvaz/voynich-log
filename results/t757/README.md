# T757 · Joining all doubtful ZL spaces changes the label comparison

**Row 10c contradicts the as-read result. Row 4a becomes untestable.**
These are the two rows flagged by the [registered rule](plan.md) for
full joining. The [T646 verdict](../t646/plan.md) is **in doubt** because
any contradiction is enough. The shared edit has no contradiction and
passes the panel rule. It also leaves more rows untestable.

| ZL input | Replicate | Weaker | Contradict | Untestable | Replicate among testable |
|---|---:|---:|---:|---:|---:|
| Original | 44 | 0 | 0 | 0 | 44/44 |
| Full | 37 | 5 | 1 | 1 | 37/43 |
| Shared | 38 | 1 | 0 | 5 | 38/39 |

![Panel outcomes, changed rows and paired differences in the ending ratio](t757.svg)

[Complete panel and control details](panel.md) · [Ending ratios](ending.md) ·
[Input inventories](inventory.md) · [Original checks](control.md)

## Why the calls changed

**10c.** The fraction of label words ending in a common closing glyph
changes little, but the comparison with matched running text moves.
With all commas joined, the label share falls below the matched 99%
interval. Joining also changes the label sample. T646 takes T409's
ZL-specific decision. T409's joint verdict with IT remains undecided.
[T734](../t734/README.md) also found a 10c contradiction after joining
all doubtful GC spaces.

| T409 input | Label words | Closing share | Matched text | Matched 99% interval |
|---|---:|---:|---:|---:|
| [Original](../t646/zl/t409.md) | 1,072 | .924 | .940 | [.921, .957] |
| [Full](full/all/t409/t409.md) | 1,032 | .922 | .950 | [.931, .966] |
| [Shared](shared/all/t409/t409.md) | 1,072 | .924 | .940 | [.922, .957] |

**4a.** The manuscript line-break z remains −1.2 throughout. The
[Latin controls](panel.md#t380-controls-for-row-4a) fail in different
ways. With all joins, the planted all-pair z exceeds its permitted
limit. With shared joins, the unmarked z falls short of three.

**Other full-join changes.** In 1f, three of the ten neighboring-glyph
tests become unclear. They are a/o and final l/r in A and k/t in B.
Row 2b's same-glyph avoidance misses the required z in B. In 6a the
German comparison peak exceeds half the manuscript peak. The two
plume effects in 9a and 9b fall just short of z = 5. Each row is weaker.

**Shared joins.** The only weaker row is 1b. In B the
[grid](shared/all/t225/t225.out) picks a1b0 over a1b1 even though
both print as .226. The [T327 negative controls](panel.md#t327-controls-for-rows-2a-2b-and-4c)
flag six cells against three allowed. This makes 2a, 2b and 4c
untestable despite successful plants.

**Shared 11d.** The [historical script](shared/all/t434g/t434g.md)
withheld the manuscript estimate because its negative control failed.
The Timm lower endpoint rounds to +0.000 but is
[+0.000233118 at higher precision](split.md). It must be at most zero.
T646's scorer tried to parse the absent estimate and stopped. Only
for this explicit control failure and missing row, the wrapper uses
T646's own failed-control call and displays “withheld”. No estimate
was imputed. The original thresholds and scripts are unchanged.

## Row 7b stays close to the original

The historical single-seed test replicates in both variants. The
[separate distance check](ending.md) also passes for full joining in A.
The mean remains below .062 and its change from ZL is within one paired
standard error. The estimate in B is much less precise under full joining.

| Section | Input | Mean R | Change from original | Paired SE | Change in SE |
|---|---|---:|---:|---:|---:|
| A | Full | .037231 | −.011678 | .021504 | −.543 |
| A | Shared | .048782 | −.000126 | .012482 | −.010 |
| B | Full | .060037 | +.010655 | .038565 | +.276 |
| B | Shared | .046683 | −.002699 | .006769 | −.399 |

T734's comparison uses mean ending ratios over ten seeds and twenty
matched page-block deletions at seed 368. The error bars describe
variability under these deletions. Parse glyphs before joining for
this comparison. The serialized and glyph-preserving samples agree.
No readable group changed its glyph parsing. The full edit loses 64
readable glyphs in A and 60 in B when a group includes an unreadable
piece. The shared edit loses none.

## What changed in the files?

The [inventory](inventory.md) includes label text and named folios.
The full edit removes every comma in the text of a locus. The shared
edit uses only [T744's shared offsets](../t744/README.md), independently
checked against [T748's native offsets](../t748/marks.csv). That sample
requires identical readable glyph sequences without drawing breaks. Of
its 227 lines, 223 have a comma at the same cut in both readings.
A chain can lose just one separator. We keep the other separators,
markup, page labels and drawing breaks unchanged.

| ZL input | Removed commas | Affected pieces | Groups they form | All tokens |
|---|---:|---:|---:|---:|
| Original | 0 | 0 | 0 | 39,026 |
| Full | 2,748 | 5,197 | 2,449 | 36,278 |
| Shared | 261 | 499 | 238 | 38,765 |

The [coverage audit](coverage.md) distinguishes T735's numeric
paragraph loci from named folios and other text. [T745](../t745/README.md)
and [T749](../t749/README.md) describe how uncertainty varies with glyphs
and repeated spellings. [T755](../t755/README.md) found older readings
often join the same pieces, but failed its power check. Neither the full
nor the shared edit supplies a ground truth about the scribe's intent.

## Checks and limits

The [as-read T646 table](../t646/table.md) reproduced byte for byte from
the archived original outputs. All scored ZL rows replicated. The
[original T369 replay](control.md) reran the historical single-seed ZL
and GC reports byte for byte and reproduced T734's paired estimates.
Both checks and the input inventories were committed before measuring
joined scores.

We used T734's substituted-reading worker. It replaced every open of
ZL3b-n with the selected ZL variant. Other inputs stayed fixed.
T358 used native drawing breaks. T611 and T630 kept the historical
original ZL reproduction checks, with the same applicable controls as
in T734. Each job checked the selected input hash and required a file
substitution before marking completion. Original headings remain in the
[full](full/all/) and [shared](shared/all/) historical score inputs.

A fresh process reproduced the inventory, panel summary, paired
arrays and ending table byte for byte. The historical panel scores
were replayed from the saved inputs. The full set of long-running
historical jobs ran once per input.

The panel counts correlated rows. Several rows share a script, data
and controls. Moving across a fixed threshold need not imply a large
change. The issue's dependence label includes failures of required
controls. Such a failure leaves the corresponding comparison unresolved.

## Reproduction

From the worktree root with NumPy and T734's data cache run

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
run_zl_job() {
    local script="$1"
    shift
    nice -n 10 ~/Source/negative-mass/.venv/bin/python3 -I -B "scripts/$script" \
        ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl "$@"
}
run_zl_job t734_joined.py --control | diff -u results/t757/control.md -
run_zl_job t757_input.py | diff -u results/t757/inventory.md -
run_zl_job t757_coverage.py | diff -u results/t757/coverage.md -
run_zl_job t757_rows.py full
run_zl_job t757_rows.py shared
run_zl_job t757_split.py | diff -u results/t757/split.md -
run_zl_job t757_end.py
run_zl_job t757_end.py report | diff -u results/t757/ending.md -
nice -n 10 python3 -I -B scripts/t757_panel.py | diff -u results/t757/panel.md -
nice -n 10 python3 -I -B scripts/t757_graph.py
```

The two worker runs skip completed jobs and accept job names after
the reading to resume any subset. To rerun all jobs from the final
scripts in a fresh checkout, first move both result folders aside.

```sh
mv results/t757/full results/t757/full-saved
mv results/t757/shared results/t757/shared-saved
```

The ending calculation accepts one reading name at a time. It checks
existing raw arrays against a fresh calculation. Use `report` alone to
rebuild the table from those arrays. All script arguments in the fault
table below follow the usual data paths where applicable.

| Script | Deliberate fault | Check |
|---|---|---|
| t757_input.py | `--mutate=archive` | Original panel bytes |
| t757_input.py | `--mutate=cut` | Native cut offset |
| t757_input.py | `--mutate=mask` | Selection mask |
| t757_input.py | `--mutate=chain` | Joined groups |
| t757_input.py | `--mutate=pair` | Paired errors |
| t757_input.py | `--mutate=edge` | Distance threshold |
| t757_coverage.py | `--mutate=record` | Omitted locus |
| t757_rows.py | `full --mutate=input` | File digest |
| t757_end.py | `report --mutate=pair` | Pairing of page deletions |
| t757_panel.py | `--mutate=rule` | Dependence rule |
| t757_panel.py | `--mutate=control` | Control status |
| t757_panel.py | `--mutate=plant` | T380 failure reconstruction |
| t757_split.py | `--mutate=seed` | Saved T434g control rows |
