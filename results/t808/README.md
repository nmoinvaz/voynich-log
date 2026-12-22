# T808 · Which findings depend on page order?

[Issue 411](https://github.com/nmoinvaz/voynich-log/issues/411) · [Plan](plan.md) · [Flagged findings](flags.csv) · [All counts](exposure.csv)

**The two proposed sequences each replace ten of the manuscript's next-page pairs.
Only two of those pairs cross quire boundaries, but that small subset exceeds the 5% threshold.**
The two sequences also drop the same four sheets from T787's sample. A flag means that the sample
depends on the arrangement. No prior score or verdict was recomputed.

![Counts under the two named proposals](page-order.svg)

## Examples

Each entry counts original units lost or reclassified. The two columns refer to the sequences in
Layfield and Davis as transcribed by S150. [Changed page identities](examples.csv) show how equal totals
can reflect different openings. The threshold applies separately to each row.

| Finding and original unit | Table 14 | Table 15 | Flag |
|---|---:|---:|---|
| F296 next page with any readable locus | 10/225 | 10/225 | No |
| F296 last readable page of one quire to first of the next | 2/17 | 2/17 | Yes |
| F743 facing pages in each reading | 8/81 | 8/81 | Yes |
| F743 recto to verso on one leaf in each reading | 0/86 | 0/86 | No |
| F198 B page turns between pages with qualifying paragraphs | 9/68 | 9/68 | Yes |
| F199 B openings only | 8/23 | 8/23 | Yes |
| F270 adjacent B pages with a complete block | 10/81 | 10/81 | Yes |
| F294, F303, F305, F706 eligible partner sheets | 4/30 | 4/30 | Yes |
| F690 eligible cuts between hand 2 leaves in each reading | 9/15 | 8/15 | Yes |
| F877 consecutive paragraphs on a ZL page | 0/251 | 0/251 | No |
| F877 consecutive paragraphs on an IT page | 0/282 | 0/282 | No |
| F879 eligible sheets | 4/26 | 4/26 | Yes |
| F893 B three-word slots in ZL | 0/9,425 | 0/9,425 | No |
| F893 B three-word slots in IT | 0/9,373 | 0/9,373 | No |

The quire joins in F296 were f73v to f75r and f84v to f85r1. Neither is in F743's
facing sample. One outer page lacks eligible paragraph text or falls outside its simple-leaf rule.
T662's literal increasing-folio comparison also rejects some genuinely facing leaves in a reordered
book. In both sequences eight old pairs leave and eight enter on physical adjacency. The literal
filter admits only four entrants. The old gate failed, so this identifies a gate sensitive to order.

## Findings to revisit

| At least one physical sample over 5% | Finding IDs |
|---|---|
| Both named orders | F198 F199 F204 F270 F271 F276 F284 F292 F294 F295 F296 F303 F305 F358 F400 F690 F706 F743 F879 |
| Additional findings in the nested grid | F301 F302 |

The list includes gates and exploratory subgroups. Consult [the inventory](inventory.csv) for the
original status. A failed control remains a failed control. Start with a frame used in the original
decision and confirm whether the alternative assembly is relevant before proposing a rerun.
The [order table](orders.csv) separates physical flags from path or filter diagnostics, borrowed
references and planned but unscored blocks. Those columns overlap. Do not add their totals.
The [flag list](flags.csv) gives the number of orders exceeding the threshold for each finding
and scope. [Ranges](ranges.csv) include stable frames as well.

For F879 the current rule drops any sheet whose two inner faces are consecutive. In a sequential
assembly every folded sheet opens internally. The four previously eligible sheets of quire M
therefore leave. No physical sheet has changed partners. Under nesting, at most one previously
eligible sheet becomes central. The position bins can change on others.

| Nesting-dependent unit | Without a depth under sequential assembly | Maximum changed under nesting |
|---|---:|---:|
| F301/F302 cross-fold leaf pairs | 12/45 | 12/45 |
| F301/F302 cross-fold page pairs | 48/174 | 48/174 |
| F879 outside-to-inside bin on original sample | 4/26 | See bin only in ranges.csv |

A sequential order has no nesting depth. The missing ranks above count only under
`unavailable`. The separate F879 eligibility test is still defined. The binding-distance
controls for partner leaves can also change when the partner identities stay fixed.

## Source coverage

The archive at revision `816e49d80f5451d258511b551060feb070ea9d41` supplies the
[page-order overview](https://github.com/alxbouchard/voynich-research/blob/816e49d80f5451d258511b551060feb070ea9d41/docs/ORDRE_DES_PAGES.md).
[Sources](sources.csv) records paths and one-based source lines with the header on line one.
[Input hashes](digests.csv) identify the exact files. No archive code ran.

| Study | Evidence and scope |
|---|---|
| S90, BOTANIQUE.md lines 24–40 | 26 partner-leaf pairs and 44 consecutive herbal pairs share six pairs. The 64 distinct pairs supply local comparisons. No full order follows. |
| S149, RAPPORT.md lines 9–13 | The traces on f24v/f23v and f8v/f7v test possible contact. The comparison marks and second views are not additional proposed orders. |
| S150, RAPPORT.md lines 32–45 | Each orders.csv line supplies both a sequential order S and a nested order N. The digits in the ID give the row. N002 is current, S062 is Table 14 and S036 is Table 15. |
| S151, RAPPORT.md lines 34–40 | The retrieval check did not pass. No candidate order can be ranked from these transfers. |

The archived opening lookup in tools/guide.py lines 201–238 identifies the contacts.csv rows.
The audit reconstructs openings directly from the order rows. All 100 contacts match the
archived current and named flags and both frequency columns. In particular, f78v and f81r
belong to one bifolium. They face in all 120 sequential orders and in 24 of 120 nested orders.
Their possible contact during production cannot choose among the sequential orders.
The enumerated frequencies are combinatorial counts, with no historical probability attached.

## What the counts mean

The baseline is voynich-log `48fab421`, through F894. The inventory links T763's two producer
lists with tasks, finding text, result files and later scripts. A shared producer need not use
the same frame for every result. For example, the task list calls the leaf-versus-opening
question T197, but the saved report and F199 use T200. F200 is about labels. The audit follows
the saved finding. It covers physical adjacency and quire or sheet positions. Word-stream lag
studies with no physical page-pair measure, whole-quire omissions, and synthetic writing
mechanisms alone are outside this test.

[Baseline counts](inputs.csv) use space-separated numeric finding IDs. Prefix each with F.
[Exposure](exposure.csv) has one row per order and frame. Each row applies individually
to every listed finding. The fraction is (lost + reclassified) / original, with no double count
for entrants. A row without any rankable original units has a blank flag. The threshold is
strictly above 5%. All orders leave the rest of the book fixed and replace only leaves 75–84.
Both joins to the rest of the book remain eligible wherever the producer permits them.

| Family | Physical input and limits |
|---|---|
| F198, F199, F204, F358 | Adjacent file pages in one language, each with a paragraph of 20 or more words. The matched tests require at least three ordered, nonadjacent alternatives in the original illustration and hand strata. |
| F270, F271, F276 | Pages with a complete 24-word block after omitting paragraph first lines, in language order. Report page pairs and weighted block pairs by lag. F276 groups successive B pages with 30 or more words in fours. |
| F284, F294, F295, F303, F305, F706 | T282 combines foldouts by folio and side. Keep the 30-word minimum and the exclusion of consecutive inner faces. A sheet moves when its four binding distances change or eligibility is lost. Reference rows count available off-sheet page pairs by exact distance, before any nearest-distance fallback. F295 further matches hand and illustration. |
| F292, F301, F302, F307 | First two versus later pages and page ranks within eligible quire-language cells. For nesting, re-form the depth-sum strata with distinct depth differences. The auxiliary M path is the undirected neighbor set in the sheet list, independent of any path score. |
| F400, F690 | Hand 2 page halves are a secondary check in F400. T620 counts represented leaves with four on each side. Show both bounding-leaf identities and split membership at fixed cut rank. |
| F683, F712 | Planned hand-specific word blocks. Both gates failed. These are input sensitivities only. |
| F743, F877, F879, F893 | Compare facing pairs separately from turns. T784 uses only paragraph neighbors within one page. T787 groups by physical sheet and bins depth at three. T799 keeps the very same page, word slots and quire, sheet, hand and illustration labels. Its published class totals are carried forward by that identity. |
| Fixed subsets | The herbal comparisons lie outside quire M. Other rows use published inventories when a permutation inside M preserves every member by construction. This applies to T304 same-sheet sets, T465 mixed quires, T656/T669 cross-quire classes and T788 alternating quires. No resampling or type matching was repeated. |
| References | References trace the physical input behind an earlier comparison, including the shared partner benchmark, F847's turn gate and the loader audits F876/F882. Their exposure does not count simulated pages as manuscript pages. |

## Reproduce

Use a checkout of this revision with the frozen ledgers. The script reads the archive in
`~/Source/voynich-research` and the project cache in `~/Source/voynich-log/dl`, including
the saved GC conversion. Run from the repository root with Python 3.10 or later.
The standard library suffices. The graph uses the project's shared drawing functions.
The original machine description is fixed in the graph for byte reproducibility.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
nice -n 10 python3 -I -B scripts/t808_order.py gate
nice -n 10 python3 -I -B scripts/t808_order.py all
nice -n 10 python3 -I -B scripts/t808_order.py verify
nice -n 10 python3 -I -B scripts/t808_graph.py
nice -n 10 python3 -I -B scripts/t808_graph.py --verify
```

[Gate checks](gate.csv) cover the archived reference counts. Deliberate errors in orientation,
opening flags, threshold, unavailable rank and baseline all failed. Use
`gate --mutate=orientation`, `contact`, `threshold`, `coverage` or `baseline` to repeat the failures.
The unmodified identity case passed. Fresh regeneration matched every generated CSV and the SVG byte for byte.
