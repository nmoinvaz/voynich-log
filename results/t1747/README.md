# T1747: do medieval scribes carry their abbreviation lean across the page turn?

**Verdict: undecided.** Only 2 manuscripts (H7, H12) pass the power forecast, and the rule needs 4. No
page's `z` was correlated with the next page's, so the question is open in both directions. Rule and
choices: [plan.md](plan.md).

![Planted copies detected per manuscript against its consecutive page pairs](power.svg)

## Deciding values

| Value | Result | Bar | Outcome |
|---|---:|---:|---|
| Manuscripts that pass the forecast | 2 | at least 4 | **undecided** |
| Positive control | not run | 18 of 20 | rule stops first |
| Negative control | not run | at most 1 of 20 | rule stops first |
| Manuscripts with `p` below .01 | not computed | at least half | |

## Page counts and forecast

A page is scored with at least 5 twin tokens. A pair is two consecutive scored pages.

| ID | Pages | Scored | Pairs | Copies of 1,000 with `p` < .01 (bar 970) | Passes |
|---|---:|---:|---:|---:|---|
| D1 | 21 | 21 | 20 | 143 | no |
| D4 | 26 | 15 | 9 | 28 | no |
| H1 | 121 | 121 | 119 | 816 | no |
| H3 | 122 | 113 | 104 | 749 | no |
| H4 | 117 | 117 | 116 | 798 | no |
| H5 | 82 | 82 | 81 | 637 | no |
| H7 | 451 | 426 | 404 | 1,000 | yes |
| H8 | 27 | 2 | 1 | 0 | no |
| H9 | 88 | 84 | 80 | 618 | no |
| H11 | 159 | 107 | 104 | 574 | no |
| H12 | 444 | 443 | 441 | 1,000 | yes |
| H13 | 184 | 184 | 183 | 956 | no |

H13 is the near miss: 956 against 970.

## Manuscripts left out

| Reason | Count |
|---|---:|
| Latin, no expansion recorded, so no twins | 21 |
| German, no twins | 2 |
| Middle Dutch, no twins | 2 |
| Middle Dutch, twins but no page with 5 tokens | 1 |
| Scored pages, fails the forecast | 10 |
| Page order not readable | 0 |

## Page order

Herne pages take the `folium` column of the metadata sheet. Every label parses and the rows are in folio
order. A page follows another when its first side is the other's last side plus 1, so a gap in the
folios is no page turn. Berlin pages take the order of the TEI `surface` elements. CREMMA order was not
needed.

## What this does not show

* Nothing about the hypothesis, for or against.
* The forecast draws `z` itself with lag-one correlation .3, as the rule words it. A real page `z` from
  few tokens is mostly noise, which would weaken a lean's correlation. So the forecast is kind to thin
  manuscripts. H7 passes on 7 twins, a median of 10 tokens a page and a median `V` of .09, against 40
  and 2.66 for H12. A rerun of this rule should not treat H7 as equal to H12.
* At `r` = .3 one manuscript needs about 190 pairs. These manuscripts hold 1,662 pairs together, so
  a rule that pools pairs, with page order shuffled within each manuscript, would have the power. That is
  a new test with its own rule, as T1701 pooled its five classes.

## Notes on the plan and the brief

* The assignment message named the IVTFF files as the loader. The corpus is T1736's medieval manuscripts,
  so no IVTFF file is read.
* The 5-token floor from the issue replaced T1736's floor of `V` at least 2. It is what brings H7 in.
* The plan's guess of about 190 pairs matched the forecast: H13 has 183 and falls just short.
* No bar was changed.

## Commands

From the repository root, Python 3.14 standard library, `nice -n 10`, at most 2 processes. `<dl>` is
`~/Source/voynich-log/dl`.

| Command | Exit |
|---|---:|
| `python3.14 -B -s scripts/t1747.py check` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1747_run.sh counts <dl> results/t1747 <scratch>` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1747_run.sh forecast <dl> results/t1747 <scratch>` | 0 |
| `sh scripts/t1747_repeat.sh <dl> <scratch>` | 0 |
| `python3.14 -B -s scripts/t1747_plot.py` | 0 |

The repeat makes `counts.json`, `order.json` and `forecast.json` again under `PYTHONHASHSEED=1`. All
three are byte-identical. No value depends on set order. The counts step found every twin list equal to
T1731's and 948 page cells equal to T1736's.
