# T1565: recount of T588's quire-parity split

Verdict: **supported**. All 305 deciding values match, to the last printed digit. B's halves differ on 3 of 12 traits
(word MI, near-repeat, types) and A's on 1 (drift), so the pre-set stop follows and the call is control-failed. No
grid or verdict text exists in `results/t588/`.

## What matched

| Value | T588 | Recount |
|---|---|---|
| A pages, half 1 / half 2 | 78 / 36 | 78 / 36 |
| B pages, half 1 / half 2 | 38 / 44 | 38 / 44 |
| Quire 13 in B half 1 | 6,786 of 8,689 (78%) | 6,786 of 8,689 (78%) |
| Quire 20 in B half 2 | 10,820 of 14,307 (76%) | 10,820 of 14,307 (76%) |
| B word MI, half 1 / half 2 | +.122 / +.063 | +.122 / +.063 |
| B near-repeat, half 1 / half 2 | +20.9% / +35.7% | +20.9% / +35.7% |
| B types per 10k, half 1 / half 2 | 2,218 / 2,916 | 2,218 / 2,916 |
| A edge excess, half 1 / half 2 | +.139 / +.146 | +.139 / +.146 |
| Split share A, whole / 1 / 2 | 33.2 / 26.7 / 25.9% | 33.2 / 26.7 / 25.9% |
| Split share B, whole / 1 / 2 | 41.2 / 32.9 / 31.9% | 41.2 / 32.9 / 31.9% |
| B traits differing with the band around half 2 | 2 | 2 |
| T581 B seed 910 | byte-identical, reader 99.29% | byte-identical, reader 99.29% |

`checks.csv` has 437 rows: 305 deciding and 132 full-precision fields of `voynich.json`. None fails. The 132 are
equal to the last bit at hash seed 0. Type and token R (`tok_R`, `typ_R`) appear only in that file and were not
recounted.

The values are those of the committed loader, which keeps the letters inside `{...}`. No older loader is needed.

## Independence

- `plan.md` and the blind pass (`blind.json`) were committed and pushed before any script was opened. No script
  header was printed before then.
- The blind pass was not blind to three points. A ledger search also printed rows F664, F1238 and F1391, which give
  the split-share rule, a byte-identical replay of T588, and how R, types per 10k and fRos are handled.
- The blind pass got A's page word counts exactly and B's on all but two pages. It did not get the trait values,
  because the reports do not define the traits. It also found 3 differing traits in B (the same three), but 3 in A
  (reset, near-repeat, drift).
- The second pass is a new standard-library implementation of the code's convention. It imports no repository script.

## Unstated steps

`unstated.csv` lists 13, each with its effect. The judged values use the code's convention.

## Departure from the plan

`plan.md` named one-edit, types, CV and h2 as exact, rightly. It also named end lock, R last, halves and drift rho,
but the code draws samples for those. The checks give end lock, R last and halves a draw tolerance. It changes no
result: every value matches within half its last digit.

## Exploratory

B half 1's types per 10k is scaled up from 8,689 words. At equal size (first 8,689 words of each half) B has 1,927
and 2,689 types, a difference of 762 against a band of 482. The third differing trait does not come from the scaling.

## Text slips in T588's files

- `results/t588/plan.md:47`: "a half of A has fewer" than 10,000 words. B half 1 has fewer too (8,689).

## Runs

From the worktree root. All exit 0.

```sh
python3 -B -s scripts/t1565_blind.py results/t1565/blind.json    # twice, identical
sh scripts/t1565_run.sh <scratch>                                 # second pass; log in run.log
PYTHONHASHSEED=0 python3 -P -s -B scripts/t1565_generator.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible \
    <scratch>/work ~/Source/voynich-log/dl <scratch>/gen ~/Source/voynich-log/dl > results/t1565/generator.json
python3.14 -B -s scripts/t1565_checks.py results/t1565/checks.csv    # twice, identical
python3.14 -B scripts/t1565_exploratory.py > results/t1565/exploratory.txt
```

- Each run uses one process at `nice -n 10`. The second pass takes under 10 s.
- The second pass gives identical output twice at hash seed 0. Seeds 1 to 4 differ only in drift rho.
- The generator run calls T581's committed generator, unchanged, for B seed 910. It needs numpy.
