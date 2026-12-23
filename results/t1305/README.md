# T1305 · Independent recount of T751

**Supported under [#908](https://github.com/nmoinvaz/voynich-log/issues/908).**
The [checks](checks.csv) pass under the reviewed convention. There are
260 deciding rows, 501 diagnostic rows and zero failures. T751's own
question remains **untestable**. The planted pattern cleared the threshold
in 15 of 20 trials and required 16. The observed correlations are descriptive.

I worked on T735, the ancestor of T745. I did not write T745 or T751.
I have no known prior exposure to either implementation. I froze the
[plan](plan.md) at `947f2396` using the four permitted T751 reports and
F841 from `bf40045f9d76e6dc7bb81651656e25f3e88b583c`. I committed and
pushed the [blind counts](blind/) at `7729f1ff` before inspecting the
reviewed scripts. I did not run or import them or use their stored draws.

## Observations

| Pooled sample | Recount |
|---|---:|
| ZL paragraph lines | 4,119 |
| Both readable without drawing breaks | 3,235 |
| Equal atomic strings | 2,089 |
| Equal strings with a ZL gap | 2,069 |
| IT joins / ZL gaps | 467 / 14,574 |
| IT joins / ZL commas | 416 / 1,163 |
| IT joins / ZL periods | 51 / 13,411 |
| IT cuts / positions inside ZL words | 209 / 58,796 |

The [excluded lines](review/excluded.csv) have no ZL gap. They account
for the entire matched-line discrepancy and 88 internal positions, with
no IT cuts. For example, f1r.6 at ZL3b-n.txt line 29 has seven internal
positions. It contributes no gap to the matching comparison. All includes
36 matched lines outside A and B. See the [inventory](review/inventory.csv).

| IT rate and reference | Pairs | Spearman | Exchange mean | Upper p |
|---|---:|---:|---:|---:|
| Joins and matched ZL doubts | 46 | +0.8890 | +0.5197 | 0.0001 |
| Joins and full GC doubts | 46 | +0.8780 | +0.4628 | 0.0001 |
| Joins and full ZL doubts | 46 | +0.8652 | +0.5006 | 0.0001 |
| Interior cuts and matched ZL doubts | 26 | −0.4956 | +0.0505 | 0.9982 |
| Period joins and matched ZL doubts, post hoc | 42 | +0.6863 | +0.1304 | 0.0001 |

[Sample estimates](review/scores.csv), rows 2–7, and [class counts](review/pairs.csv).
The pooled matched rank survived the blind pass. The GC reference
required additional eligibility rules. The period-only analysis was
outside the original gate. These results do not establish correct word
division or independent judgments by the transcribers.

## Why the plant changed

| Stage | Class order | Exchanges | Seed indices | Detections |
|---|---|---|---|---:|
| Blind | Provisional | Blind | 1–20 | 16 |
| Change order only | T745 | Blind | 1–20 | 15 |
| Change sampler | T745 | T745 convention | 1–20 | 15 |
| Reviewed | T745 | T745 convention | 0–19 | 15 |

The labels and their membership were the same. The parity weights
depend on the **order** of the labels. The change shifted the sum of
weights from 21,410 to 22,105. The [order-only pass](order_only/gate.csv)
crossed the decision threshold without changing any observed marks or
joins. This is a sensitivity check on the reconstruction. Only the
reviewed convention decides the recount.

[Stages](stages.csv) records missed trials. The blind and order-only
IDs are one-based seed indices. The exchange and review rows use the
published trial numbering, seed index plus one. The [extra seed](review/extra_seed.csv)
is used only for the staged comparison. [Reviewed trials](review/gate.csv)
use the fixed zero-based window. Each printed trial total, rank and
detection flag reproduced.

## Unstated steps and effects

The [ledger](unstated.csv) gives source lines and effects, including
conventions delegated to earlier scripts and choices confirmed unchanged.

| Step | Reviewed convention and effect |
|---|---|
| Frame and offsets | Match numbered P loci and exclude lines without ZL gaps. The main gap count stays fixed. |
| Class indices | Left y, n, l, r, o, s, m/g, other. Right o, ch/sh, q, d, a, l/r, gallows, other. Index parity changes the plant. |
| Plant | Generate all doubts before joins and calibrate expectations. Trial 1 uses index 0. |
| Exchange | Draw subsets in batches by line size and flag count. Rejection sampling uses little-endian 16-bit draws. This reproduced the null estimates. |
| Full references | Use the ZL frame and exclude whole unreadable comma-linked groups. Full ZL and GC gap counts become 29,684 and 31,413. |
| Native GC | A literal vertical bar is a GC glyph. The mapping treats it as unreadable. The blind parser confused it with a drawing break. |
| Secondary tests | Reset the random stream for internal and period-only exchanges. Compare periods to the full matched ZL doubtful rate. |
| Class tables | Exchange shares are simulated means. The zero-denominator convention prints zero for an empty interior class. |

During review I corrected my native GC parser. With comma-run filtering
already applied, separating the native bar from the temporary gap marker
removed seven apparent gaps and one doubtful mark. The [line audit](review/gc_parse.csv)
lists all affected raw GC loci, including f107r.32 at GC2a-n.txt line
5100. The correction cleared seven preliminary diagnostic differences.
It left the IT/ZL score and plant unchanged. The blind files remain intact.

## Text review

No numerical slips found. Two labels need qualification.

1. `results/t751/gate.md:3` and `results/t751/tables.md:15` label the
   total as matched glyph strings. The code also requires at least one ZL
   gap (`scripts/t751_join.py:61`).
2. `results/t751/tables.md:28,33` label the A and B rows “decides”.
   Only All decides under `results/t751/plan.md:41`. The gate failed,
   so all scores remain descriptive.

## Reproduction

Use Python 3.10.21 and the standard library, one process at nice 10.
The shell uses jq to extract the GC table. [Input hashes](blind/inputs.csv)
cover the three transcriptions and mapping. ZL and IT cache files compared
byte for byte with the archive copies. The blind script retains its original
assumptions for audit. Use the reviewed outputs for the decision.

```sh
set -e
dl=~/Source/voynich-log/dl
out=$(mktemp -d)
for phase in blind review; do
  jq -r '.GC | to_entries[] | [.key,.value] | @tsv' results/t442/t442b_tables.json |
    nice -n 10 python3 -I -B "scripts/t1305_${phase}.py" "$dl" "$out/$phase"
done
nice -n 10 python3 -I -B scripts/t1305_stages.py "$dl" "$out"
nice -n 10 python3 -I -B scripts/t1305_checks.py "$out"
for phase in blind review order_only; do
  diff -r "results/t1305/$phase" "$out/$phase"
done
cmp results/t1305/stages.csv "$out/stages.csv"
cmp results/t1305/checks.csv "$out/checks.csv"
```

Two runs of each calculation produced byte-identical files. The checks
use source-line references, exact integers, printed precision and the
row-specific three-standard-error tolerances in the plan. The ledger
is a written audit.
