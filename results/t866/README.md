# T866 · Drawing marks change estimates, with no changes to the rerun verdicts

**Refuted for the direct reruns.** The largest change concerns paragraph length. Splitting words
at drawings reduces the magnitude of the negative correlation in both readings. Both still pass the
registered rule. None of the six manuscript score steps or three affected audit comparisons changes
its decision. The [comparison](comparison.csv) has the original and corrected values.
The [caveat proposals](caveats.csv) are for coordinator review.

| Finding | Measure | Original | Both markers split | Decision in both |
|---|---|---|---|---|
| F296 | Page hits exact / within one edit | 5 / 25 | 5 / 25 | exploratory |
| F296 | Random comparison hits | 45 / 286 | 50 / 298 | exploratory |
| F355 | ZL stacked matches / expected | 228 / 415.7 | 227 / 415.1 | undecided |
| F916 | Page-turn D, ZL / IT | 7 / 6 | 7 / 6 | refuted |
| F919 | Repeated chunk Q, ZL / IT | .293 / .294 | .286 / .286 | undecided |
| F931 | Paragraph rho, ZL / IT | −.3176 / −.3032 | −.2062 / −.1965 | supported |
| F936 | Frequency rho, ZL A / B | −.2280 / −.2453 | −.2477 / −.2345 | supported |
| F936 | Frequency rho, IT A / B | −.2353 / −.2393 | −.2498 / −.2408 | supported |

F296 still has no quire matches. F355's IT report is identical. For F916, both IT counts fall
by one. Its p moves from .2037 to .1975. F919 remains below its refutation band. The corrected
F931 restricted correlations are −.2377 and −.2479. This reproduces the direction of F951.
We retained the original page filter and restricted count conventions. F949 and F951 review
more than boundary handling. This audit does not resolve their other concerns.

| Prior audit | Frames rerun | Comparison |
|---|---:|---|
| [F876](t763.csv) | 4 | T294 rare-word exposure unchanged |
| [F897](t807.csv) | 12 | T294 branch exposure unchanged, both edge definitions |
| [F896](t808.csv) | 480 | T294 readable-page and quire edges unchanged across orders |

## Parser inventory

The [plan](plan.md) fixes the scope at 69a33373. Commit c70da43e froze the [fixture table](fixtures.csv)
before scores. It covers 122 paths in 105 modules. The [whole-parser comparison](whole.csv) also
checks 13 complete readers against joined and separated controls. The deliberate T294 misclassification
failed. For each source fragment the probe measures the boundary after its tag operations before later
filters. This avoids treating a discarded one-letter word as evidence of a join. Character-only
paths can lose the written separator while preserving exactly the same character positions.
The scan covers recognizable Python gap replacements, segment splits and generic tag substitutions.
Indirect delegation and generated code can escape static inspection.

| Numeric loci with marks | ZL3b | IT2a |
|---|---:|---:|
| Dash lines | 624 | 662 |
| Dash marks | 754 | 875 |
| Tilde lines and marks | 6 | 0 |

The issue counted 627 ZL dash lines in the full file. T442 excludes the named fRos page.
Its loci 20, 62 and 87 account for the difference. No input was altered to equalize those counts.
See [markers](markers.csv). All six tilde joins lie on f34r.4–9. Each joins two written words into
one. The [cut table](cuts.csv) checks the exact neighbors by concatenation.

The coordinator limited tilde-only paths to inventory. [Tilde exposure](tilde.csv) gives potential
joins at the parser input before later alphabet, length, page or analytical filters. A general P0
reader gets six joins involving twelve pieces in ZL. A file or locus filter excluding these records
gets zero. IT has none. These are exposure counts. They do not imply that every consumer actually
used the affected tokens. [Import candidates](imports.csv) link modules by imports and literal
script references, then use the T763 producer map and T809 crosswalk. A helper import can be unused
or serve only an unrelated function. Dynamic dispatch can be missed.

## Exclusions and unchanged inputs

| Task or finding | Reason and potential effect |
|---|---|
| T827 F915, T830 F917, T834 F927, T859 F945 | Stored gates stopped scoring. Reparsed inputs could alter a future gate. No new scores. |
| T451 F547 | Plant Lf labels include dash marks. The existing star-name control failed before scoring. A future input could change. |
| T432 and T432b F488, T435 F491 | Lz has no gaps. The extra label glyph-count paths remove separators anyway. No effect. |
| T413e F441 | Positions count letters and uncertainty marks. Dots contribute zero. The complete fixture confirms invariance. |
| T569 F651, T757 F855, T840 F929, T856 F950 | The candidate operations compare letter streams, count commas or ignore boundaries. Inserting dots leaves those operations unchanged. |
| T835 F928, T842 F933 | T806 splits both marks. Their generic tag deletion feeds a quality flag only. |
| T468 F551, T481 F688 | HTML cleaning outside the manuscript. |
| T785 F882, T796 F887 | Search hits in source patch strings. T785 also invokes T294 indirectly, so side counts may move. |
| T822 F913, T864 F955 | Indirect consumers of T294 and T859 respectively. Their sensitivity remains open. T864 calls T859.load even though T859's own gate stopped. |
| T809 F902, T855 F949, T857 F951, T858 F952 | Deliberate legacy or sensitivity modes. Changing them would erase the contrast under review. |
| prep and prep3 | Legacy scratch preparation with no standalone logged score. Their derived word lists could change. |
| T390 F407 and other decoding studies | Outside the agreed scope. No assessment of their findings. |

See [excluded source matches](excluded.csv) for the remaining rewrite and non-reader paths.
All original studies, control files and ledger rows remain untouched. Manuscript-only copies omit
the unrelated Naibbe row in T831 and the external rows in T848. The score runner normalizes CSV
line endings and trims trailing spaces in T294's printed text. Each main score has a 30-minute
limit. No score timed out.

## Replay

Use the task branch or a worktree with its original scripts and ledgers. Set REPO to the local
voynich-research checkout and DATA to the local dl directory. Use the project Python environment.
The inventory depends on the frozen script and ledger versions. Later merges can add importers.
Omit --verify to regenerate. Run the mutation separately and expect a nonzero exit.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
nice -n 10 python3 -I -B scripts/t866_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t866_inventory.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t866_score.py "$REPO" "$DATA/bible" scripts "$DATA" 831 843 848 828 322 294 --verify
nice -n 10 python3 -I -B scripts/t866_audits.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t866_report.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
```

```sh
nice -n 10 python3 -I -B scripts/t866_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=drop
```
