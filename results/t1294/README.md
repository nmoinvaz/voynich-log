# T1294 · Conjugate leaves outside the herbal quires

**Supported under [#897](https://github.com/nmoinvaz/voynich-log/issues/897).**
In the matched nonherbal sample, two leaves from one sheet shared
more vocabulary on average than leaves from different sheets at the
same distance in the same quire, hand and Currier language. Eight of
the nine matched pairs belong to Currier B, spanning hands 2 and 3.
This extends the pooled finding beyond the Herbal A sample of T1286.
The test cannot establish writing order or a separate effect for each hand.

## Controls and sample size

The [plan](plan.md) was pushed at `41e10afb` before counting. The
[controls](control/gate.csv) were pushed at `9dfc9ac3` and
[reported before scoring](https://github.com/nmoinvaz/voynich-log/issues/897#issuecomment-7983958468).
Each [trial](control/plants.csv) replaced 5% of the tokens of one
randomly chosen leaf of every eligible conjugate pair with draws from
its partner. The rule required upper p < .01.

| Reading | Matched | Minimum | Detections | Required |
|---|---:|---:|---:|---:|
| ZL3b | 9 | 5 | 20/20 | 16/20 |
| IT2a | 9 | 5 | 20/20 | 16/20 |

The original corpus also meets the cutoff. The plant checks detection
on the augmented corpus. It cannot isolate the effect of adding tokens
or calibrate false positives.

## Observed scores

D is the average difference between a conjugate pair's word-count
cosine and its comparator pool mean. Each draw independently replaces
each conjugate cosine with one uniform draw from its own pool, keeping
the means fixed. Both inclusive tails add one to numerator and denominator.

| Reading | D | Draws ≥ D | Draws ≤ D | Upper p | Lower p |
|---|---:|---:|---:|---:|---:|
| ZL3b | 0.0711528424 | 1 | 19,999 | 2/20,001 | 20,000/20,001 |
| IT2a | 0.0773706403 | 0 | 20,000 | 1/20,001 | 1 |

[Scores](control/score.csv), rows 2–3. Both readings meet D > 0
and upper p < .01. They cover the same leaves. The p-values apply
to the specified comparator draws. Comparators can share leaves with
the targets.

## Which leaves contributed

We excluded any quire containing an herbal page, including mixed quires.
The [leaf ledger](control/leaves.csv) records ZL3b header lines,
sheet codes, surviving ranks, accepted paragraph token counts on each
side and exclusions. T1286 used the same matching and scoring code.
Here each leaf needed usable paragraph text on both sides in the
reading under test, a consistent known hand and a known language.

[Pair counts](control/pairs.csv) include every nonempty combination of
quire, distance, hand and language. Both readings gave the same lists.
The last column counts different-sheet pairs in matched pools.

| Quire | Hand | Currier | Eligible leaves | Conjugates | Matched | Comparators |
|---|---:|---|---:|---:|---:|---:|
| M | 2 | B | 10 | 5 | 4 | 20 |
| S | 1 | A | 4 | 2 | 1 | 2 |
| T | 3 | B | 10 | 4 | 4 | 20 |
| Total | | | 24 | 11 | 9 | 42 |

| Quire | Matched folios in order of increasing distance | Unmatched conjugates |
|---|---|---|
| M | f79–f80, f78–f81, f77–f82, f76–f83 | f75–f84 |
| S | f100–f101 | f99–f102 |
| T | f108–f111, f107–f112, f106–f113, f105–f114 | None |

Only surviving leaves count toward distance, so f108 and f111 are
adjacent. The outer pairs in M and S lacked same-distance comparators.
Quires I through L lacked known language tags throughout each leaf.
In N, f85 and f86 each lacked one side in the numbered headers. The
named Rosettes view was excluded as planned. In T, f115r lacked a
definite hand and f116v lacked language and usable paragraph text
(ZL3b lines 8271 and 8499). No subgroup tests were run.

## Verification

The [arithmetic audit](audit.csv) uses T1286's unchanged audit script.
It regroups the reader's loci by folio, checks token totals, normalizes
vectors before computing dot products and checks D to absolute tolerance
`1e-14`. [Contrasts](contrasts.csv) lists each contribution. The mean
of the pool maxima minus the corresponding means bounds every simulated
draw. Both bounds exceed the observed D, so zero upper hits for IT2a
does not imply an impossible draw.

| Reading | Positive contrasts | Maximum possible pseudo-D |
|---|---:|---:|
| ZL3b | 7/9 | 0.0742799082 |
| IT2a | 8/9 | 0.0807026390 |

Run from the repository root with the [pinned files](plan.md). Python
3.10.21, standard library, one process at a time. Check matched counts
and both pass flags before scoring. The score command enforces both.

```sh
set -e
dl=~/Source/voynich-log/dl/ivtff
out=$(mktemp -d)
python3 -I -B scripts/t1294_count.py gate "$dl" "$out/control"
cat "$out/control/gate.csv"
python3 -I -B scripts/t1294_count.py score "$dl" "$out/control"
python3 -I -B scripts/t1294_audit.py "$dl" "$out/control" "$out"
diff -r results/t1294/control "$out/control"
cmp results/t1294/contrasts.csv "$out/contrasts.csv"
cmp results/t1294/audit.csv "$out/audit.csv"
```

Fixtures passed for mixed quires, side coverage, foldouts, parsing,
matching, replacement, cosine, ties and decisions. Two runs produced
byte-identical CSV files.
