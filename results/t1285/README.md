# T1285 · Recount of T739 (#888)

**Supported under the reviewed conventions.** All deciding comparisons
agree exactly. Binomial alone passes the registered criteria. This is
a reproducibility check using the original random streams. It does not
estimate how often the recommendation would survive different seeds.

| Compared quantity | T739 | Recount |
|---|---:|---:|
| Fixed maximum false-positive rate | .0502 | .0502 |
| Binomial maximum false-positive rate | .0502 | .0502 |
| Mid-p maximum false-positive rate | .0695 | .0695 |
| Largest rise in points, fixed / binomial / mid-p | 99 / 26 / 96.5 | 99 / 26 / 96.5 |
| Largest drop in points, same order | 2.5 / 2.5 / 5 | 2.5 / 2.5 / 5 |
| First persistent 80% crossing in E, same order | 19.6 / 45.9 / 14.9 | 19.6 / 45.9 / 14.9 |
| Post hoc groups below 80% | 18 | 18 |
| Previously passing groups among them | 8 | 8 |

[Plan](plan.md) · [Report arithmetic](arithmetic.csv) ·
[All comparisons](checks.csv) · [Unit records](recount/) ·
[Unstated conventions and source lines](unstated.csv)

## Independence and scope

I did not write T739 or T736. The earlier session had displayed portions
of both scripts, including T739's binomial draw and beginning of subset
selection and T736's reading_groups. It also showed related loader and
plant code. This review was not fully blind.

The plan was pushed at `243e938d`. For the first pass in this assignment
I used only T739's plan, notes, report and F829 plus the authorized
definition texts from T658, T708 and T721 and F740, F796 and F811.
The first arithmetic calculation overflowed when converting a large
binomial coefficient to float. The replacement uses successive probability
masses. I pushed the table arithmetic at `e5f67797` and fixed outer cell
padding at `fb3c50f0` before opening the reviewed implementation or logs
for this assignment. This pass could check derived numbers only.

I then inspected the implementation and independently reconstructed
the inputs, draws and plant with the conventions below. No earlier
scripts were imported or run. The simulation uses exact rational
expectations, per-page Boolean matrices and shuffled column indices.
The comparison step separately reads the archived numbers. It checks
the prior gate labels against their saved T732 and T736 records.
It does not rerun those earlier experiments.

## Unstated steps

| Issue | Reviewed convention |
|---|---|
| Population | All eligible ZL margin rows. Restricting to pages with post-stem pairs would change the sweep. |
| Records | Adjacent retained paragraph lines on a page. Keep the first alternative and ligature contents. Treat only the dash gap as a drawing split. |
| Sample | Shuffle sorted page keys. Skip an overshoot only after accumulating positive expectation. Sort the selected pages again before exchanges. |
| Seeds | Zero-based offsets from 739 for page choice, 839 for the sweep, 939 for the reference and 1039 for the later groups. |
| Streams | Null, unplanted controls, then trials. Share each fresh starting exchange across plants. Consume fixed swaps before drawing the binomial goal. |
| Targets | Round half up for fixed, compare one uniform variate per pair for binomial. |
| Swaps | Rank admissible swaps by page, gain and index. Keep an already high total. Count failed attempts as misses. |
| Moments | Use population SD for the null. Include unsuccessful trials in achieved means. |
| Mapped rows | Require equal token counts, omit tilde gaps, intersect readable records. Use the reading's own hand and language and ZL's section. |
| Output | Percentages round to even on ties. Preserve the unrounded control rates for decisions. |

## Discrepancies and limits

The [comparison ledger](checks.csv) gives original file and line, field,
both values, absolute tolerance and role. JSON references identify the
record by its label line unless a field line is given. Each recount
filename is the matching line of [the T739 report](../t739/t739.md).
The raw detection and short false-positive tolerances are in counts.
Long false-positive tolerances are in proportions.

| Check | Count |
|---|---:|
| All field comparisons | 1,339 |
| Deciding comparisons | 420 |
| Deciding differences | 0 |
| Context differences | 51 |

- **Below-cut detections.** [T739 L86](../t739/t739.md#L86) attributes
  them to failures. Every fixed trial reached or exceeded its goal.
  [L17](recount/17.json) has a goal of 5 and cutoff of 8. Two starting
  exchanges already cleared the cutoff. A successful increase from
  below the goal stops at the goal, so it cannot account for either
  detection. This explains [all 13 affected comparisons](checks.csv#L1242-L1254).
- **Unused mid-p means.** All 35 original JSON rows leave this accumulator
  at zero. Fixed and mid-p use the same attained totals. The table
  correctly shares the fixed mean. See `scripts/t739_gate.py` lines 73–80
  and 224–226. The ledger compares the zero fields with the actual means.
- **Rate summaries.** [F829](../../findings.csv#L830) already corrects
  the .050 claim. The peak .0502 clears the plan's .055 limit. At
  E 4.93 the binomial count is 57/200, or 28.5%. The range 2–15 in
  [L90](../t739/t739.md#L90) applies to fixed and binomial. Mid-p reaches
  18/200 on [L26](recount/26.json).
- **Rounding.** For [IT2a hand 5](recount/77.json#L13-L16), converting
  149/40 directly to binary float prints 3.73. Adding the seven pair
  contributions as in the earlier run gives 3.7249999999999996 and
  prints 3.72. The launcher requests Python 3.14. Using compensated
  summation in 3.10 reproduced every archived E exactly, including
  [this row](checks.csv#L1329-L1330). No gate changes.

## Reproduction

Use the repository root at the branch tip, Python 3.10.21, and cached
ZL3b, IT2a and GC2a in `~/Source/voynich-log/dl/ivtff/`. The GC conversion
uses `results/t442/t442b_tables.json`. The review base was
`6732d0efddd0c5af6ba4ef43d01cef9d731edd9d`. One process at a time.
Both simulation runs exited 0. All unit files, arithmetic and final
comparison files were byte-identical across runs. The expanded checks
were applied separately to both saved simulations.

```sh
set -e
scratch=$(mktemp -d)
py=~/.local/share/uv/python/cpython-3.10-macos-aarch64-none/bin/python3
dl=~/Source/voynich-log/dl
for run in a b; do
    nice -n 10 "$py" -I -B scripts/t1285_audit.py "$scratch/$run-arithmetic.csv"
    nice -n 10 "$py" -I -B scripts/t1285_sim.py "$dl" "$scratch/$run"
    nice -n 10 "$py" -I -B scripts/t1285_compare.py "$scratch/$run" "$scratch/$run-checks.csv" "$dl"
done
diff -r "$scratch/a" "$scratch/b"
cmp "$scratch/a-arithmetic.csv" "$scratch/b-arithmetic.csv"
cmp "$scratch/a-checks.csv" "$scratch/b-checks.csv"
```
