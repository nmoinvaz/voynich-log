# T1051 · Recount of T833

[Issue 654](https://github.com/nmoinvaz/voynich-log/issues/654) · [Plan](plan.md) ·
[Checks](checks.csv) · [Unstated steps](unstated.csv) · [Recounted lines](lines.csv)

**Supported.** T833's counts and shuffle means reproduce under the reviewed reader's
conventions. All 805 page and length strata match `t833/bins.csv`. The verdict depends on
one of those conventions: a length counts transliteration characters, so `ch` is 2.

| Scope | Lines | Differ | Mobile | Pairs | S | Published mean | Exact mean | Sampled mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Pooled | 4,118 | 1,661 | 3,445 | 3,911 | 711 | 695.3 | 695.1229 | 695.1226 |
| A | 1,557 | 603 | 1,198 | 1,443 | 263 | 252.4 | 252.3519 | 252.3295 |
| B | 2,466 | 1,005 | 2,177 | 2,383 | 419 | 415.2 | 415.0648 | 415.0699 |

The five counts equal the published ones in every row. The exact means equal the
`exact_mean` column of `t833/score.csv` to 6 decimals.

## Blind pass

The [blind pass](blind/score.csv) was committed at `db460caf`, before I opened any script.

* Matched: lines, differing lines, pairs and S in all three rows.
* Failed: mobile lines (3,479, 1,193, 2,217) and the pooled and A means (700.92, 259.74).

The cause is the glyph length. The plan counted `ch`, `sh`, `cth`, `ckh`, `cph` and `cfh` as
one glyph. That moves [1,794 lines](blind_bins.csv) to another length bin.

## Unstated steps

Each row changes one convention from the judged reading. Values are pooled. "Fails" counts
the 15 integer checks and the 3 means over all scopes.

| Step | Judged (reviewed code) | Alternative | Mobile | S | Exact mean | Integer fails | Mean fails |
|---|---|---|---:|---:|---:|---:|---:|
| Glyph length | one per character | `ch` etc. as one | 3,479 | 711 | 700.92 | 3 | 2 |
| Pages | `f<n>r/v` only | fRos too | 3,445 | 711 | 695.12 | 0 | 0 |
| `[a:b]` | first reading | last | 3,423 | 776 | 758.27 | 9 | 3 |
| `'` | a unit | dropped | 3,435 | 703 | 687.79 | 9 | 3 |
| `?` | a unit | dropped | 3,440 | 708 | 689.85 | 8 | 3 |
| `@nnn;` | one unit | per character | 3,424 | 711 | 696.44 | 3 | 2 |
| Bin edges | 1–10, 11–20 | 0–9, 10–19 | 3,470 | 711 | 697.81 | 3 | 2 |

Also taken from the code, with no alternative run: `<->` and `<~>` leave no unit in the
stream, ligature braces are dropped and their letters kept, and A and B follow ZL `$L`.

## Controls

* Bridging omitted lines adds one pair, f106r.28 with f106r.30 (`ZL3b-n.txt:7173` and
  `ZL3b-n.txt:7175`). IT2a has no f106r.29. S stays 711.
* Page-only strata give 4,073 mobile lines and a mean of 687.80.
* The exact tail equals full enumeration of 18 assignments, on a toy with a missing line
  and a page break.
* T832's flag file has no rows, so the excluding-IDs arm equals the main one.
* Two runs gave byte-identical CSVs. Input SHA-256 values match `t833/anchors.csv`.

## p-values, beside

| Scope | T833 (NumPy, 9,999) | Own sample (9,999) | Exact |
|---|---:|---:|---:|
| Pooled | .1337 | .1270 | .1266 |
| A | .0898 | .0883 | .0889 |
| B | .3851 | .3764 | .3761 |

The exact tail comes from a per-page dynamic program. T833's pooled value is 2.1 binomial
standard errors above it. All values are above .05, so T833's "refuted" call is unchanged.

## How independent

* Own parser and statistics, standard library only. No reviewed script was imported or run.
* Before the plan I read the #436 rule and the T833, T798 and T832 READMEs and plans. They
  state the published counts, so the pass was not blind to the targets.
* Memory from earlier recounts held facts on the T442 reader (`'` kept, `f<n>r/v` only,
  first alternative). The blind pass kept fRos, which changes no number.
* The character length was adopted after reading `t833_gate.py` and `t442_ivtff.py`.
  It is fitted, not independently confirmed.
* The strata were compared with `t833/bins.csv`. It stores no line pairs, so pairs are
  checked only by count.

Not rerun: the NumPy gate (8/100 and 100/100) and T833's toy.

## Reproduce

Python 3.10, from the worktree root. Each script sets below-normal priority. About 1 min.

```sh
DL=C:/Users/nathan/Source/voynich-log/dl
py -3.10 -I -B scripts/t1051_recount.py $DL results/t1051 --set glyph=char pages=rv
py -3.10 -I -B scripts/t1051_compare.py $DL . results/t1051
```

Without `--set` the first command gives the blind reading.
