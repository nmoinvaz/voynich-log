# T1132 · Independent recount of T883's two fRos call changes

[Plan](plan.md) · [Checks](checks.csv) · [Controls](controls.csv) · [Blind counts](counts_blind.csv) · [Paragraph-rule counts](counts_strict.csv)

**Supported.** Rebuilt from the plans of T883, T784, T856 and T841 and from `ZL3b-n.txt` alone, every count is exact:
43/251 and 44/254, 452 and 456, the cutoff 43.45, and the call change from page scale to untestable.
All 23 checks pass. No failing case.

| Measure | Original | With fRos | Stored | Match |
|---|---:|---:|---|---|
| T784 equal adjacent pairs / pairs, ZL3b | 43/251 | 44/254 | 43/251, 44/254 | yes |
| T784 pairs two apart (equal) | 120 (22) | 122 (22) | 120 (22) | yes |
| T856 C1 short paragraphs | 452 | 456 | 452, 456 | yes |
| T856 C1 retained paragraphs / edges | 258 / 1,628 | 258 / 1,628 | 258 / 1,628 | yes |
| T784 call, stored bars | page scale | untestable | same | yes |

fRos adds four paragraphs of 2, 2, 3 and 4 lines (ZL3b-n.txt:5307, 5420, 5423, 5427). That is three adjacent pairs and one equal pair,
and four short paragraphs. fRos is hand 4, so the hand cells 1/A (29 of 115, bar 30.0) and 2/B (14 of 115, bar 14.15) do not move.
Under base 2, 44 exceeds 43.45 and 43 does not. With the pooled cell present under both bases and neither hand present under both,
T784's rule 6 gives untestable.

## Controls (run first)

* Toy IVTFF with known paragraphs, pairs and short counts: exact. A mutant with no paragraph marks fails to reproduce the toy sizes. A mutant without the `$Q` filter changes the toy count. The call function returns all five calls on fixtures.
* Positive control on the real file: a replay of T784's stated draws (seed 784, 20 unplanted bases, pools in sorted key order) reproduces the stored bars and null means exactly: base 2 43.45 and 37.95, base 1 37.5 and 30.9 (checks T17, T18). Pool counts match (11 with 2 alone, 34 with 10 alone).
* Exact null means (base 1 32.17, base 2 38.69) sit within 20-draw noise of the stored 30.9 and 37.95.
* T841's retained paragraph keys equal `results/t841/paragraphs.csv`.

## Unstated steps

Taken from the reviewed code after the blind counts were written (`counts_blind.csv`). Each is a plan defect, not a failing check.

| Step | Plan says | Reviewed code does | Effect on the numbers |
|---|---|---|---|
| Page-name test | T784: "paragraphs in P loci". T856/T841: "T832's A/B page map", pages with `$L` A or B | T784 `f[0-9a-z]+` (lowercase only). T856 `f[0-9]+[rv][0-9]*`. Both drop fRos | The premise of T883. Read literally, T856's plan admits fRos from its header (`$L=B`) and would give 456 in the original, not 452. The 452 depends on the code's folio regex |
| T784 paragraph rule | "from `<%>` to `<$>`" | Counts lines only from a `<%>` until a `<$>`. Lines outside any mark are dropped | f84v lines 42–51 (ZL3b-n.txt:5148) have neither mark. T794 splitting keeps them: 252 pairs, 121 two apart. Strict gives 251 and 120. Equal count 43 either way |
| T841/T856 paragraph rule | "T794 explicit": split at page change, start, previous end | Same, so f84v 42–51 is a 10-line retained paragraph | Needed for 258 retained and 1,628 edges. T784 and T841 use different paragraph rules on the same file |
| Alone page in base 2 | "A page alone in its (stratum, bin) keeps its own sizes" | Shuffles its sizes inside the page | Exact base 2 null mean 38.69, not 38.41. Replay with the code's rule reproduces 43.45 exactly |
| Locus type and indicator | `xP` | Indicator in `@+*=&-`, type `P` plus any subtype (P0, Pt, Pb) | None. fRos is Pb |
| Glyph units (cth ckh cph cfh ch sh), apostrophes, `[a:b]`, `{..}`, commas, `<->`, `<~>` | T856: stated in its plan. T784 and T883: not used | Only line counts and emptiness enter C1 and T784 | None. No interior line is empty under my reading, and T784 uses line counts only |
| Cutoff | "95th percentile of the 20 unplanted bases" | Fixed once per sample. T883 holds the original's 43.45 | See below |

## Dependence on Monte Carlo draws (exploratory)

The call change holds only with the stored cutoff. The cutoff 43.45 is a 20-draw percentile. These rows were run after the main check.

| Sample | Base 2 bar, own 20 draws (seed 784) | Base 2 bar, 20,000 draws | Observed | Share of draws at or above |
|---|---:|---:|---:|---:|
| Original | 43.45 | 47 | 43 | .212 |
| With fRos | 48.00 | 48 | 44 | .189 |

Rerunning T784's whole procedure with fRos admitted raises the base 2 bar to 48.0 and the call stays page scale (44 < 48).
So the new call is an effect of holding the bar fixed. T883's README says so: "the stored cutoffs describe the original sample".
The 43.45 itself sits below a converged 95th percentile (about 47).

## Scope

* T883's other findings, the T726 guard and the coverage tables are not reviewed here.
* The recount shares the prose rules with T883, T784 and T856. It cannot catch a flaw in the rules.
* The strict paragraph rule was chosen after the blind count gave 252 pairs. It is labeled exploratory and was confirmed against the reviewed code afterward (`scripts/t784_pairsize.py:26-30`).

## Replay

```sh
nice -n 10 python3 -I -B scripts/t1132_recount.py dl/ivtff/ZL3b-n.txt results/t784/score_ZL3b.json OUT
```

Standard library only, about 25 s. Two runs were byte-identical. Solver not used (`git log -1 --format=%h -- solver`: 83af5b9).
