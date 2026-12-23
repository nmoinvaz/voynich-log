# T1348 · Independent recount of T646 on GC2a

**Supported under [#951](https://github.com/nmoinvaz/voynich-log/issues/951).**
Every testable row and the tally match F790 under the frozen convention.
There are no failing checks. The replication share is 90.48%, above the 80% bar.
The verdict depends on how the ending link in 7b is classified.

| Rule | Testable | Replicate | Weaker | Contradict | Unresolved | Structure |
|---|---:|---:|---:|---:|---:|---|
| Issue with F790's same-side count | 42 | 38 | 3 | 0 | 1 | Stands |
| T646 README's reading of the issue | 42 | 38 | 4 | 0 | 0 | Stands |
| T646 plan and table | 42 | 38 | 3 | 1 | 0 | In doubt |

[Calls by row](calls.csv) · [Totals including strict finding and item counts](tally.csv) ·
[Comparisons](checks.csv) · [Frozen plan](plan.md)

## The four exceptions

| Row | GC2a result | Reason |
|---|---|---|
| 1b | Both layouts choose a1b0 | Removing the first glyph helps. Neither winner removes a last glyph. |
| 1f | 9 of 10 context-set | In A the a/o switch before a closer gives z 3.788, below 4. |
| 9b | Nearby plume z 4.961767 | The bar is 5. Use the unrounded score. |
| 7b | Agreement-like in A, undecided in B | A crosses the class threshold without reaching the issue's significance threshold. |

For 7b, remove identical and one-edit neighbors from the across-word pairs only.
Compute the ratio of ending-to-ending excess information to within-word excess
information, shuffling within pages. To measure uncertainty in A, assign pages
in first-seen ZL, IT and GC order cyclically to 20 blocks. Refit after omitting
each block with seed 368. The jackknife SE is the population SD of these
estimates times sqrt(19). See [deletions](review/jackknife.csv) and [test](review/ending.csv).

| Layout | Published R | Recount R | Class threshold | Jackknife SE | Distance in SE |
|---|---:|---:|---:|---:|---:|
| A | .078 | .077998 | .062 | .015703 | 1.019 |
| B | .069 | .068379 | .072 | — | — |

Only A is across the boundary. Its distance falls below the one-sided cutoff
of 1.645. The significance test concerns the class boundary, not the distance
from ZL. The jackknife measures variation across pages. The simulation errors
in checks.csv measure variation across random draws.

## Text and scoring differences

Line references use base `ae88a08e8e10f54f71133841e25766f669e106e8`.

| Source | What differs | Effect |
|---|---|---|
| `tasks.csv:647`, `findings.csv:791`, `results/t646/README.md:45–47` | The task defines weaker as a same-side miss. F790's listed counts leave one testable row unnamed. The README calls 7b weaker under the issue. | “Unresolved” is our label for that residual, not a quote from F790. It stays in the denominator. |
| `results/t646/plan.md:48–57`, `results/t646/table.md:26,55`, `scripts/t646_score.py:194–196` | The plan accepts an opposite class by itself. The table deliberately uses this stricter rule. | This accounts for the entire verdict difference. |
| `results/t646/table.md:12–13,18`, `scripts/t646_score.py:125–136` | The table also requires the observed statistic to be outside every null draw. The scorer checks z only. | Independent checks of both conditions pass for 2a, 2b and 4c in both layouts. |
| `results/t646/table.md:19`, `scripts/t646_score.py:159–161`, `results/t646/gc/t330.md:8,12` | “Word” means mean edit distance D here. The exact-word column W would give +0.5 instead of −2.8. | Both are below the cutoff. D reproduces the table. |
| `results/t646/plan.md:25–28`, `scripts/t646_run.py:8–10,125–129,176` | The plan omits the special placement of the echo gap before the last word. | Only the echo adapter puts gaps inside lines. These positions give no evidence of where a drawing occurs. |
| `results/t646/gc/t330.md:1`, `results/t646/gc/t358.md:1`, `scripts/t646_run.py:4–6` | The GC outputs retain ZL titles or paths from the original scripts. | They describe the wrapper's input slot. The recount reads GC2a directly. |

**Control limit on 6a.** The GC peak is .053515 with z 6.891. Both manuscript
criteria pass. Half the peak is .026757. The highest control prints as .027,
so the printed precision alone cannot establish a strict inequality
(`results/t646/table.md:23`). As planned, the comparison uses the published
control outcome (`results/t646/gc/t358.md:11,20–21`, `scripts/t646_score.py:178–181`).
Controls, 4a, 11a, moved rows and exploratory claims were outside scope.
No control was rescored.

## What the reports left unspecified

[The full table](unstated.csv) gives each reviewed step, source and effect.

| Rows | Reviewed step | Effect |
|---|---|---|
| Adapter | Resolve first alternatives, preserve multi-character units and reject unreadable tokens. Split on commas and dots. | A later token can become the opener. |
| Paragraphs and gaps | Group by starts and page changes. Keep end flags for tests that use them. Union numbered ZL and IT gap loci. | 642 flags give 592 internal gaps in the echo view. |
| 1a–1i | Keep empty cuts, choose the correct near-copy filter, condition on frame and page and omit missing closers in M1. | 1b and 1f miss. The run and body tests pass. |
| 2a–3b, 4c | Restrict movable target positions, repair self-pairs and cross-fit common-word effects by page half. | The junction and direction calls survive. |
| 4b, 4d–5a | Condition on stripped vocabulary, shared initials, repeated joins, inner ranks or opening class as appropriate. | All pooled absence or continuation criteria pass. |
| 6a–6b | Use the internal gap view for aligned starts only. Contrast matched continuations at adjacent lags. | The peak and copied-run interval both clear the manuscript bars. |
| 7a–7c | Distinguish global and page shuffles. Standardize placement against the archived external feature panel. | Only 7b changes class. Both vowel profiles remain nearer the letter centroid. |
| 8a–8c | Center the line residual only. Keep the line vector fixed for paragraph permutations. Exclude paragraph tails from fullness. | All three calls return. |
| 9a–9e | Use mixed frames and page-by-frame permutations. Preserve the preceding random draws. | 9b stays just below its bar. |
| 10a–10c | Use eligible word windows, directed edit pairs and the label reader's wider page pattern. | Including literal alphabetic fRos tokens raises the label sample from 917 to 936. |
| 11b–11f | Preserve whole-line cleanliness across all headers. Apply each page or paragraph restriction separately. | The five intervals use different page populations. All clear their bars. |
| L1, L5 | Rank by observed openings and pool small sections before simulating chains. | The top-ten share and lag-two ratios remain below their limits. |

## Independence and inputs

I did not write T646 or T442. I had seen `scripts/t442_load.py` and
`scripts/t442_ivtff.py` in earlier work and had used the IVTFF helper.
I know of no prior exposure to T646 code. Neither project's scripts were
imported or run for this recount.

The plan was pushed at `2ffe8119`. Toy checks were committed at `5482d568`
before scoring. The [blind inventory](blind/loci.csv) and
[printed-bar audit](blind/printed.csv) were committed at `48f1f331`
before opening the restricted code or results. The allowed reports lack
the complete pooled conversion table. The blind pass could record raw
features and audit published bars, but could not recompute adapted scores.
Only the reviewed measurements decide the result.

| Blind audit | Count |
|---|---:|
| Numbered raw loci | 5,218 |
| Printed values clearing their bars | 33 |
| Visible misses | 4 |
| Missing definitions or comparator values | 4 |
| Rounding boundary | 1 |

Inputs are local. [Input hashes](blind/inputs.csv) identify the transcriptions.
[Adapter hashes and counts](review/adapter.csv) identify the two in-memory views.

```text
~/Source/voynich-log/dl/
├── ivtff/
│   ├── GC2a-n.txt
│   ├── IT2a-n.txt
│   └── ZL3b-n.txt
└── bible/
    ├── Latin.xml
    ├── Italian.xml
    └── German.xml
```

GC supplies the measured words. IT and ZL supply gap marks and page order.
The conversion uses `results/t442/t442b_tables.json` after the blind pass.
The reference XML files supply sizes and order for advancing random streams.
ZL scores and external calibration thresholds stay fixed. For 7c the published
external feature rows of `results/t646/gc/t391.md` supply rounded reference
centroids. GC features and distances are recomputed.

The adapter, sampling and comparisons are in `scripts/t1348_*.py`.
This is an independent runner with shared statistical helpers. It reuses
T1308, T1316, T1318 and T1339 recount functions for distances, continuation,
splits and edits. It also uses the archive's information functions, item
feature extractors, page summaries, clustering and regression routines.
The imports in each module identify the shared code. A common error in a
shared helper could survive this check. All readers describe the same pages.

## Checks and reproduction

| Check | Result |
|---|---:|
| Deciding calls and tally fields | 49 passed |
| Other comparisons | 210 passed |
| Failed comparisons | 0 |
| Scripts passing fixtures and rejecting mutation | 14 |
| Generated CSV files identical on rerun | 21 |

Exact counts and classes require equality. For printed values allow half
the last printed unit plus four times the root sum of squared simulation
SEs. Use unrounded recount values for decisions. The `T646` field carries
the reference value or the issue interpretation described above.
The strict totals omit the original out-of-scope “not testable” column.
Checks retain the method and both errors. For z scores the normal
approximation uses the original draw count and the original statistic
(full precision where available). For sign-flip p use binomial error.
For other missing original moments, use the independent estimate at the
same draw count. Paired ratios retain covariance. Quantile errors use
empirical order-statistic resampling. These are estimates of simulation
uncertainty, not significance tests.

Matching a reviewed convention does not require identical random streams.
Separate streams affect 1i, the B ending ratio and some layout intervals.
L5 uses Python's random generator in place of NumPy. Reference rounding
also affects 7c. None of these differences exceeds the frozen tolerance.

Run from the worktree root with Python 3.12 (tested on 3.12.14). Earlier
Python versions may fail to parse the archive helpers. The commands run
serially with the standard library. Use a fresh output directory.

```sh
set -e
data=~/Source/voynich-log/dl/ivtff
out=$(mktemp -d)
run_recount() {
    nice -n 10 python3.12 -I -S -B "$@"
}
for script in scripts/t1348_*.py
do
    run_recount "$script" --verify
    code=0
    run_recount "$script" --mutate || code=$?
    test "$code" -eq 1
done
run_recount scripts/t1348_blind.py "$data" "$out/blind"
for name in data slots marks junction links breaks openings placement layout finals echo
do
    run_recount "scripts/t1348_$name.py" "$data" "$out/review"
done
run_recount scripts/t1348_checks.py "$out/review" "$out"
run_recount scripts/t1348_repeat.py "$data" "$out"
diff -r results/t1348/blind "$out/blind"
diff -r results/t1348/review "$out/review"
for name in checks calls tally
do
    cmp "results/t1348/$name.csv" "$out/$name.csv"
done
```
