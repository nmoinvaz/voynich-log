# T1322 · Independent recount of T638

**Supported under [#925](https://github.com/nmoinvaz/voynich-log/issues/925).**
All 66 deciding checks passed. The original T638 call remains **undecided**.
Two of 270 diagnostic checks failed. One concerns the definition of a
mark. The other compares a simulated mean with a published exact mean.
Neither changes the manuscript result.

| Reading | Gallows under full | Gallows under short | D | 95% page interval | Permutation p | Call |
|---|---:|---:|---:|---:|---:|---|
| ZL3b | 96/103 (93.2%) | 319/372 (85.8%) | +0.075 | +0.007 to +0.140 | 0.0788 | Undecided |
| IT2a | 105/136 (77.2%) | 319/373 (85.5%) | −0.083 | −0.172 to +0.001 | 0.9658 | Not leaning |

[Reviewed scores](review/scores.csv), rows 2 and 9. Neither reading
meets the leaning criterion. ZL's upper bound exceeds .10, so the
two readings cannot jointly meet the not-leaning criterion either.
The [blind scores](blind/scores.csv) already gave these fractions and
the same calls. No inference about the editor's intent follows.

## Failed diagnostic checks and text review

1. **Mark wording** at `results/t638/plan.md:93`. The text gives 729
   shared marks. Its own literal `<%>` rule at line 35 gives 724 shared
   P loci. Counting every `@` block start as well gives 729.
   [Five extra starts](extra_starts.csv) explain the difference.
   At f84r.37 neither file has a literal mark (ZL3b-n.txt:5082 and
   IT2a-n.txt:3399). These block starts have no eligible line above.
2. **Simulation diagnostic** at `results/t638/marks.md:16`.
   The ZL Currier A exact mean is +0.0689189 and reproduces the
   printed +0.069. The separate draw mean is +0.06726. Rounding first
   as planned gives a difference of .002, just above the .0019803
   allowance. The unrounded difference from the printed value is
   .00174. The failed row stays in [checks.csv](checks.csv).
   T638 computes the printed center exactly at
   `scripts/t638_marks.py:124–132,171`. There is no numerical error
   in the published center.

A separate scope clarification concerns `results/t638/plan.md:4`
and `results/t638/README.md:80–81`. The earlier quick count agrees
when the named Rosettes view is included and the rare benches are
set aside. The fixed test excludes that view and counts rare benches.
The [inventory bridge](review/quick.csv) reconciles both sets of counts.

## Independence and inputs

I did not write T638 or T442. I previously read and used the shared
T442 IVTFF reader and inspected its mapping code in other work. I have
no known prior exposure to T638 code. I wrote a fresh parser for this
recount. No original analysis code was imported or executed.

The base was `b43fa462b6da23a1fb95ee7345a91e2120678f1f`. Before
counting I used issue #925, the four permitted T638 reports, tasks.csv
line 639 and findings.csv line 718. The [plan](plan.md) was pushed
at `e922d34b`, the toy checks at `f2976a9b` and the blind pass at
`71621dc5` before code review. Simulated editors, downstream T611/T635
recomputations and post hoc analyses were excluded. This includes the
centered-line removal mentioned in F717.

The [input hashes](review/inputs.csv) cover files under
`~/Source/voynich-log/dl/ivtff/`. ZL3b-n.txt and IT2a-n.txt were
byte-identical to the archive copies. GC2a-n.txt and FG2a-n.txt supplied
only transferred marks in planned descriptive comparisons.

## Unstated steps and their effects

The [ledger](unstated.csv) gives the conventions, source lines and
effects. [Stages](review/steps.csv), [changed loci](parse_changes.csv)
and [changed short calls](review/changes.csv) preserve the audit.

| Step | Convention and effect |
|---|---|
| Rare benches | A trailing h is optional. ZL f99v.37 changes the inventory by one gallows opening at a block top. |
| Apostrophes | Remove before resolving compounds. Seven further ZL lengths change. |
| Adjacency | Use the locator and the numeric step between P loci. IT f11v.6 enters and f106r.30 leaves. Both are unmarked. |
| Page reference | Remove any P immediately followed by a marked P on the page, even across an invalid pair. Keep the page end. |
| Short cutoff | Strict integer comparison. Seven ZL and eleven IT unmarked pairs switch to short after the median correction. No fixed marked start switches. |
| Sensitivity | At .7, f86v3.18 moves to short in both readings. Its upper line has 26 glyphs and both reviewed medians equal 38. |
| Unknown openings | Two marked pairs per reading leave D. Their upper-line lengths and page context are retained. |
| Drawing gap | The sensitivity uses the literal drawing break on the upper locus. The alternative gap marker changed no flag. |
| Permutation | Shuffle each movable list in place across draws. This changes the random stream and recovers both reported p values. |
| Center | The displayed expected D is exact. [Draw means](review/sample_means.csv) follow the score row order and are checked separately. |
| Page resampling | Use contributing pages only and restart the seed. No fixed-test sample was undefined. |
| Transferred marks | Match panel and numeric line, default missing marks to false and rebuild the reference on ZL. |
| Joint call | The two individual calls differ, so no additional veto is needed to obtain undecided. |

## Verification

Each p and percentile has its own three-standard-error tolerance in
the [check ledger](checks.csv). Exact counts have zero tolerance.
Every permutation tail is within .02 of the independent hypergeometric
convolution. The largest absolute difference was .01830. The script
reports failed diagnostic rows separately from the decision.

Run from the repository root with Python 3.10.21 and the standard
library. Use one process at nice 10. Each script accepts `--verify`
for the toy checks and `--mutate` for a deliberate error on the
strict cutoff. The expected exit codes are 0 and 1 respectively.

```sh
set -e
data=~/Source/voynich-log/dl/ivtff
out=$(mktemp -d)
for script in scripts/t1322_*.py; do
  nice -n 10 python3 -I -B "$script" --verify
  rc=0
  nice -n 10 python3 -I -B "$script" --mutate || rc=$?
  test "$rc" = 1
done
nice -n 10 python3 -I -B scripts/t1322_count.py "$data" "$out/blind"
nice -n 10 python3 -I -B scripts/t1322_review.py "$data" "$out/review"
nice -n 10 python3 -I -B scripts/t1322_checks.py "$data" "$out"
diff -r results/t1322/blind "$out/blind"
diff -r results/t1322/review "$out/review"
for file in checks.csv parse_changes.csv extra_starts.csv; do
  cmp "results/t1322/$file" "$out/$file"
done
```

All toy checks passed. All three mutations exited 1. Independent
runs reproduced every generated file byte for byte.
