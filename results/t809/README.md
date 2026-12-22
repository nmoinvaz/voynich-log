# T809 · Do missing words create false neighbors?

[Issue 412](https://github.com/nmoinvaz/voynich-log/issues/412) · [Rule fixed before counts](plan.md)

Yes. A loader that deletes a word can join the surviving words on either side.
Blocking only deletions marked `?` works for the two IT2a phrase samples. On ZL3b a
barrier must also cover numeric codes and apostrophe words to prevent every crossing.
No score was run. The audit measures exposure and cannot tell whether an effect changed.

## Selected counts

Each row counts occurrences. A false window contains a jump across at least one deleted slot.
Lost windows were present on the native lines but absent after filtering. A question-mark
barrier suppresses a false window if any omitted word in it contains `?`. The last column
counts false windows that survive that barrier. Blocking every omission leaves zero.

| Sample | Reading | Native | Emitted | False | Lost | Blocked by ? | False left |
|---|---|---:|---:|---:|---:|---:|---:|
| T328 within lines, including gaps | ZL3b | 30456 | 30167 | 164 | 453 | 63 | 101 |
| Same | IT2a | 29933 | 29855 | 49 | 127 | 49 | 0 |
| T328 drawing gaps | ZL3b | 736 | 732 | 7 | 11 | 3 | 4 |
| Same | IT2a | 769 | 769 | 12 | 12 | 12 | 0 |
| T328 line breaks within paragraphs, all pages | ZL3b | 3312 | 3311 | 77 | 78 | 23 | 54 |
| Same | IT2a | 3277 | 3277 | 15 | 15 | 15 | 0 |
| T328 break references on gap pages | ZL3b | 1348 | 1348 | 32 | 32 | 5 | 27 |
| Same | IT2a | 1279 | 1279 | 3 | 3 | 3 | 0 |
| T790 triples, pooled | ZL3b | 17727 | 17512 | 195 | 410 | 62 | 133 |
| Same | IT2a | 17416 | 17347 | 69 | 138 | 69 | 0 |
| T799 triples, B | ZL3b | 9498 | 9425 | 68 | 141 | 17 | 51 |
| Same | IT2a | 9390 | 9373 | 18 | 35 | 18 | 0 |
| T806 rule, B | ZL3b | 12865 | 12725 | 44 | 184 | 19 | 25 |
| Same | IT2a | 12560 | 12538 | 7 | 29 | 7 | 0 |

The [source rows](units.csv)
keep physical breaks independent of in-line spaces. T799 reuses the B subset of T790.
T806 was still running at the freeze. Its reconstructed rule requires both words to be
third through penultimate, with no drawing gap touching either word. Position changes
alone remove some native links with both words retained.

| T790 false triples by first applicable cause | ZL3b | IT2a |
|---|---:|---:|
| Contains a question mark | 62 | 69 |
| Pure numeric codes | 7 | 0 |
| Letters mixed with codes | 61 | 0 |
| Other, all involving an apostrophe | 65 | 0 |

A window with multiple omissions counts once. `multiple` records the number spanning
several exclusion classes. Causes use the priority shown above. The `apostrophe`
column tracks non-question crossings containing an apostrophe in the other class.

## Flags and coverage

A flag requires strictly more than 5% false or lost windows over that row’s original emitted
count. [Producer flags](flagged.csv) has no rows. The highest false share among measured
inputs was T386’s four-word windows across a line break. The highest loss share was T060’s
A bin beginning at position six or later, excluding the last pair.

| Input with the largest share | Reading | Count | Emitted | Share |
|---|---|---:|---:|---:|
| False, T386 across | ZL3b | 119 | 3290 | 3.6170% |
| Lost, T060 position 6+ | ZL3b | 93 | 1931 | 4.8162% |

[Loader flags](loader_flags.csv) has 21 overlapping screens, all for the T409 reader.
It deliberately removes single-glyph words before studying endings. If that filter is
used to join the remaining paragraph words, lost links can exceed the threshold. The
reader itself does not build these pairs. These flags do not implicate a finding.

| T409 filter applied to A+B within lines | Emitted | False | Lost | Blocked by ? |
|---|---:|---:|---:|---:|
| ZL3b | 29055 | 964 | 2365 | 61 |
| IT2a | 29288 | 442 | 1087 | 49 |

[The finding map](inventory.csv) and [script map](scripts.csv) combine the T763 and T792 maps
with local sources through the frozen commit. They cover the ledger but cannot prove which
branches ran. The static search also finds glyph pairs, vertical alignments, generators
and unrelated operations. T763’s `pair` is usually a vertical pair of line openings.
Those words are outside this adjacency audit.

| Finding status | Findings | Interpretation |
|---|---:|---|
| Mapped, input | 44 | At least one identifiable producer input |
| Mapped, parent only | 36 | Counts before narrower cuts or draws |
| Helper candidate | 169 | Can reach a shared adjacency function and a reader |
| Static candidate | 224 | Potential adjacency syntax only |
| No direct site assigned | 421 | No matching site verified |

The [producer rows](producer_counts.csv) label the input stage, parent pools, companion
readings and the T806 rule separately. Parent rates apply only to that pool. An input
is the set the producer constructs before downstream scores, draws, permutations or
other transformations. Some studies have multiple inputs. The absence of a flag does
not bound exposure within narrower samples, unresolved programs, generated text or
individual pages. Empty inputs are marked unscored. Counts for overlapping rows must
not be summed.

[Helper screens](helper_screens.csv) are possible parent windows on the combined A+B sample
for traced calls. [Loader screens](loader_screens.csv) describe the effect of a reader's
word filter on paragraph slots. For readers taking an arbitrary folio, including other
locus types or returning only metadata, these are standardized parent comparisons.
No per-finding denominator is assigned from either table. `t434_load.toks` denotes
the tokens field and `t072_uncertain.inline` the script's inline loop.

## Reproduction and checks

Each reading's [source digest](sources.csv) covers the original file. [Slot counts](slots.csv)
classify words before links. The plain parser resolves first alternatives, splits doubtful
spaces, preserves drawing gaps and retains brace contents. Other modes discard brace
contents, fuse words at a drawing gap, join doubtful spaces, allow numeric codes, retain
written words, apply T409's length cut or include all paragraph lines for T434. The
parser and selection keys identify the relevant view. A native position is the page,
locus and ordinal before deletion in that view. It identifies occurrences even for repeats.

The two views apply the same position filters. `lost_excluded` means at least one original
member was excluded. `lost_retained` counts native windows whose surviving words no
longer qualify together. `new_selection` counts newly eligible but physically contiguous
windows. The barriers act on emitted windows without reflow or restoration. The CSV
also gives losses over native windows. T790 holds its original pages fixed. T619 holds
the original mixed-frame slots fixed, including separate marks on the same word.
T434 excludes unclean lines before building its windows.

The synthetic battery covers repeated spellings, edge losses, successive omissions,
an entire excluded line, forbidden boundaries, carried gaps, length cuts and overlapping
triples. The independent check uses only the files and selection rules in common.
It reconstructs absolute source positions for T328 and T806, then counts contiguous
runs for the T790 pairs and triples. [Independent counts](independent.csv) agree in
every cell. Additional frozen counts in `verify` cover the early brace filter, pair positions,
literal separators, gap-page references, stroke cuts, clean lines, plume strata, one-offs
and written junctions.

Two discrepancies were resolved. The first T622 check counted singletons on later lines
alone. The study defines them over all B before selecting later lines. Applying that
order restored both reported totals. A separate T409 check initially compared ZL3b
with the IT2a row because its lookup omitted the reading. Comparing by reading matched
both emitted and false pair counts.

Run from the log root at the audit commit with the frozen ledgers and producer sources.
Each command reads the native files as data or reads local script text. All generated
CSV files matched byte for byte in a separate output directory.

```sh
REPO="$HOME/Source/voynich-research"
OUT=results/t809
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 BLIS_NUM_THREADS=1
nice -n 10 python3 -I -B scripts/t809_independent.py "$REPO" > "$OUT/independent.csv"
nice -n 10 python3 -I -B scripts/t809_audit.py "$REPO" "$OUT" "$OUT/independent.csv"
nice -n 10 python3 -I -B scripts/t809_map.py "$OUT"
```

Each mutation below failed as required on its synthetic check before manuscript counts.

```sh
nice -n 10 python3 -I -B scripts/t809_audit.py "$REPO" "$OUT" "$OUT/independent.csv" --mutate=barrier
nice -n 10 python3 -I -B scripts/t809_independent.py "$REPO" --mutate=gap
```
