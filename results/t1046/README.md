# T1046 · An independent recount of T832's P-line ID pairing

[Plan](plan.md) · [Checks](checks.csv) · [Per-ID results](pairs.csv) · [Variants](variants.csv) · [Run log](run.log)

**Supported.** Rebuilt without T832's code, every count reproduces exactly under T832's own parse
convention. All 7,717 nominal distances, candidate counts, nearest-number sets and flags in T832's
`distances.csv` also match to four decimals.

| Count | IT2a, T832 | IT2a, recount | GC2a, T832 | GC2a, recount |
|---|---:|---:|---:|---:|
| Union IDs | 4,024 | 4,024 | 4,024 | 4,024 |
| Missing | 1 | 1 | 0 | 0 |
| Duplicate | 0 | 0 | 0 | 0 |
| Short | 164 | 164 | 166 | 166 |
| Eligible | 3,859 | 3,859 | 3,858 | 3,858 |
| Own number is the unique nearest line | 3,859 | 3,859 | 3,858 | 3,858 |
| Reciprocal swaps | 0 | 0 | 0 | 0 |
| Flags | 0 | 0 | 0 | 0 |

The one missing IT2a line is f106r.29 (ZL3b-n.txt:7174). No eligible line had a tied or different
nearest line, so `checks.csv` holds no failing case. Two runs of the final configuration were
byte-identical (`checks.csv`, `pairs.csv`, `run.log`).

## Scope

* The plan's inputs were T832's README and plan, the T832 row of `tasks.csv` (which carries the #435
  rule; the issue itself was not reachable), T653's plan and tables, and T442's survey and sources.
* The recount is standard library only, in `scripts/t1046_recount.py`. T832's, T442's and the glyph
  scripts were read only after the first full run.
* Not rebuilt: T653's retained and excluded samples, and T832's 20-trial gate. The A/B inventory
  (1,557 and 2,467 lines) comes from ZL's page headers alone. The GC conversion table is T442's pooled
  table, read from `results/t442/t442b_tables.json`, not relearned.
* Distances were compared with T832's at four decimals, because the recount writes four.

## Controls

Run first, all passed (see the top of `checks.csv`).

| Control | Result |
|---|---|
| Edit distance on five known pairs | 5 of 5 |
| Fast routine against a full-matrix routine, 200 generated pairs | 0 disagreements |
| Glyph splitting (cth, ckh, sh), separators, `@NNN;` code, GC conversion | 5 of 5 |
| Toy page: one missing, one duplicate, one short line, one planted swap | counted 1, 1, 1; both swapped IDs found |
| ZL against itself | 3,861 eligible, all match themselves, no ties, no swaps |
| Swap two IDs on every page of the other reading | matches fall below eligible, as they must |

## Unstated steps

Each row was run both ways. The verdict reading is T832's convention. "Counts" are the eight
count rows above. "Distances" is the number of the 7,717 published rows that differ.

| Step | Plan | Code's convention (verdict reading) | Other reading run | Counts | Distances |
|---|---|---|---|---|---|
| Page filter, fRos | "A/B pages" | The T442 reader's page pattern `f\d+[rv]\d?` drops fRos (11 P lines in ZL3b and GC2a, none in IT2a) | Include fRos | Six checks fail: union 4,035 in both, IT2a missing 12, GC2a short 170, eligible 3,865 and matched 3,865. Every eligible line still matches. | 10 |
| GC `@NNN;` codes | "nonletter codes kept as literals" | The code looks each code up in the table, finds none, and so gives one `?` | Keep the code as its own literal | None move | 10 GC rows differ, e.g. f111r.51, f113v.6, f13r.2 |
| `{...}` ligature braces | not stated | T442's reader keeps the content, drops the braces | Whole braces one unit | IT2a short 167, eligible 3,856; GC2a short 167, eligible 3,857. Four IDs go eligible to short: f24v.6, f57r.11, f96v.7 (IT2a), f57r.11 (GC2a). | 695 |
| `{...}` dropped with content | not stated | | Drop the content | IT2a short 172, GC2a short 172. Fourteen status changes (`variants/brace_drop_status_diffs.csv`) | 855 |
| `[a:b]` | not stated | First alternative | Last alternative | None move | 1,013 |
| Apostrophe | not stated | One literal | Dropped | None move | 160 |
| Separators `.` `,` `<->` `<~>` | "Remove separators" | Split tokens, then concatenate | none needed | No effect by construction | 0 |
| Glyph set | "T632 EVA glyph units" | `cth ckh cph cfh ch sh` else one letter (`song_check.TOK`) | same | none | 0 |
| Locus type | "P locus" | Any `P*`, any locator character | same | none | 0 |
| Other readings' own `$L` and paragraph flags | "by page and P number" | Ignored; ZL's page language decides | Checked: no other-only ID on a ZL A/B page, and no page whose A/B tag disagrees with ZL's | none | 0 |
| Short | "at least 15 units in both" | Unique in both and either side under 15 | same | none | 0 |
| Nearest | "closest match" | Strict unique minimum of the row; ties not matched | same | no tie occurred | 0 |

Two plan defects follow.

* The fRos exclusion and the brace handling are fixed only by pointing at T442's reader. A reader who
  keeps braces whole, or drops their content, gets 1 to 8 fewer eligible lines than T832's. The
  verdict on matching is unchanged, but T832's short and eligible counts then fail.
* A reader who keeps GC's high-ascii codes as literals gets the right counts and ten wrong GC
  distances. The plan's wording ("after conversion") allows both.

Which readings reproduce the published counts:

| Reading | Counts | Distances | Failed checks |
|---|---|---|---|
| Verdict (code's convention) | 8 of 8 | 7,717 of 7,717 | 0 |
| Independent default (GC codes literal) | 8 of 8 | 7,707 of 7,717 | 0 |
| `[a:b]` last | 8 of 8 | 6,704 of 7,717 | 0 |
| Apostrophe dropped | 8 of 8 | 7,557 of 7,717 | 0 |
| Braces whole | short and eligible fail | 7,022 of 7,717 | 6 |
| Brace content dropped | short and eligible fail | 6,862 of 7,717 | 6 |
| fRos included | union, missing, short, eligible fail | 7,707 of 7,717 | 6 |

[All variants](variants.csv), with each failing ID as file:line in
[`variants/`](variants) (`*_status_diffs.csv`).

## What this does not show

* It does not show the nearest line is the same physical line. It shows the rule's arithmetic holds.
* It shares the pooled GC table and the ZL, IT2a and GC2a files with T832.
* It cannot separate ZL's and IT2a's shared errors.

## Reproduction

From `~/w649`, standard library only, about 3 minutes per run at `nice -n 10`:

```sh
python3 -I -B scripts/t1046_recount.py dl/ivtff results/t442/t442b_tables.json OUT --tag=gccode_unknown --gccode=unknown
python3 -I -B scripts/t1046_compare.py results/t832 OUT/gccode_unknown/pairs.csv OUT/gccode_unknown/compare.csv
python3 -I -B scripts/t1046_statusdiff.py results/t832 OUT/gccode_unknown/pairs.csv OUT/gccode_unknown/status_diffs.csv
```

Variant flags: `--bracket=second`, `--brace=atomic|drop`, `--apos=drop`, `--fros`, no `--gccode`.
`scripts/t1046_summary.py RUN_DIR OUT.csv` builds `variants.csv`.
