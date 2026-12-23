# T1266: recount of T677's opening pairs against the panel (#869)

**Verdict: supported.** All 475 deciding checks pass. Under the reviewed code's parse
conventions, none of the 15 panel texts that pass the power gate has an excess opening pair,
and the Voynich has 10 in ZL3b, 7 in GC2a and 8 in IT2a.

## Checks

| Quantity | Compared | Failed |
|---|---:|---:|
| Paragraphs, lines, eligible pairs (21 rows, in `report.md` and `gate.md`) | 126 | 0 |
| Gate pass or set aside | 42 | 0 |
| Eleven named classes | 42 | 0 |
| Excess pairs, eligible, shortages kept and displaced (19 scored rows) | 76 | 0 |
| Pair sets and values in `tables.md` (1,951 pairs, 21,461 values) | 38 | 0 |
| Same-opening O/E | 20 | 0 |
| Set-aside texts not scored | 4 | 0 |
| Found 16/20 or more (draw-based) | 42 | 0 |
| Clean shuffles with no call (draw-based) | 42 | 0 |
| Calls in 20 shuffles (draw-based) | 42 | 0 |
| Negative control: three spoiled values give exactly three failures | 1 | 0 |

| Draw-based value | Own draws | Largest miss |
|---|---|---:|
| Found 16/20 | 100 planted draws per eligible pair | 0.00 SD |
| Clean shuffles with no call | 1,000 shuffles per row | 1.42 SD |
| Calls in 20 shuffles | the same 1,000 | 1.42 SD |

Found is close to deterministic. The planted count is fixed, so only the other pairs' p-values
move between draws. No pair was found in 14 to 99 of 100 draws, and all 21 found counts equal
T677's.

Every case is in `checks.csv`.

## Disagreements

One, in prose, not deciding. F767 (`findings.csv:768`) gives the set-aside texts as
397-1,200 lines. The shortest is Hymns at 391. F1220 already records it.

## Blind pass

The four files do not fix the parse. From them alone (`blind.json`, pushed before any reviewed
script was opened):

| Reading | Paragraphs | Lines | Eligible | Excess | T677 excess |
|---|---:|---:|---:|---:|---:|
| ZL3b | 740 | 4,130 | 90 | 8 | 10 |
| GC2a | 775 | 4,130 | 96 | 7 | 7 |
| IT2a | 772 | 4,118 | 90 | 8 | 8 |

The blind GC2a row read v101 characters without T442's table, so it is not comparable.

## Unstated steps

Taken from the reviewed code. The last column turns one convention the other way on ZL3b
(GC2a for step 5). T677's ZL3b row is 712 paragraphs, 4,023 lines, 89 eligible, 10 excess.

| # | Step | Convention taken | Source | Other reading |
|---:|---|---|---|---|
| 1 | Which pages count | only pages with a $L language (A or B) | `scripts/nulls_hapax_confirm.py:26` | keep the rest: paragraphs 740, lines 4118, eligible 89, excess 10, shortages kept 0, displaced 4 |
| 2 | Paragraph start | `<%>` or locus marker @, or a new page | `scripts/nulls_hapax_confirm.py:23` | `<%>` and page only: paragraphs 709, lines 4023, eligible 89, excess 10, shortages kept 0, displaced 4 |
| 3 | Opening word | first word made only of a-z; `<->` splits words | `scripts/nulls_hapax_confirm.py:25` | first token as is: paragraphs 712, lines 4024, eligible 90, excess 8, shortages kept 0, displaced 3 |
| 4 | Braces | {x} kept as x; [a:b] read as a | `scripts/nulls_hapax_confirm.py:24` | braces dropped: paragraphs 712, lines 4024, eligible 89, excess 11, shortages kept 0, displaced 3 |
| 5 | GC2a alphabet | rendered to EVA with T442's table | `scripts/t677_gate.py:35` | v101 read as is: paragraphs 636, eligible 50, excess 0 |
| 6 | Paragraphs of 4 lines or fewer | no line moves | `scripts/t658_screen.py:35` | follows from first two and last staying |
| 7 | Two-sided p above 1 | capped at 1 | `scripts/t658_pairs.py:42` | no BH pass changes |
| 8 | Displacement | a shortage is hidden by an excess with smaller p sharing its upper or lower symbol; ties by class code | `scripts/t658_pairs.py:71` | excess counts do not depend on it |
| 9 | Orientation-upper | forward count, each paragraph's two-way total held | `scripts/t658_pairs.py:274` | not used by the verdict |
| 10 | Planted count | 1.7 x mean rounded half up; a count outside the null support is not found | `scripts/t658_pairs.py:258` | not measured |
| 11 | Found | BH pass among all eligible pairs and observed above expected | `scripts/t658_pairs.py:266` | not measured |
| 12 | Calls in shuffles | every BH pass, excess or shortage | `scripts/t677_gate.py:66` | not measured |
| 13 | Same-opening O/E | per language; adjacent same-page lines; expected sum c(c-1)/n per page | `scripts/t677_score.py:52` | four report columns follow it |
| 14 | Poured layout | whole pages of ZL's lines that the stream covers; the page that overflows is dropped | `scripts/t389_panel.py:137` | sets lines and paragraphs of Apicius and Timm (re-cut) |
| 15 | Panel paragraph | a start flag or a page change in T389's lines | `scripts/t389_panel.py:175` | stated in part by the plan |
| 16 | Panel word streams | per-text cleaning, sources and ciphers as in T389 | `scripts/t389_panel.py:109` | classes and counts follow it |
| 17 | Own-line pages | 30 lines a page (Timm 29); Gibberish by its `____` and - marks | `scripts/t389_panel.py:187` | sets paragraphs and lines of stage 2 |

Steps 3 and 4 move the ZL3b excess count, to 8 and 11. It stays far above the panel's 0 and
above the rule's line of 3. The panel was not rerun under the other readings.

## Not checked

- Equality with T658's 89 rows. Its files were not read. The 89 eligible pairs per reading match.
- A replay of the reviewed seeds.

## How independent

- The blind pass used `results/t677` and F767 only. It was pushed first.
- The loaders in `t1266_texts.py` were then rewritten from the reviewed code. The panel counts are
  not blind to it.
- The exact null, BH, orientation and the planted sampler were written for this task. No T677,
  T658 or T389 script was imported or run.
- The sampler and the null are checked against full enumeration at every start.
- The panel sources are not on this machine, so they were fetched again (`t1266_fetch.sh`,
  hashes in `sources.sha256`). Pliny, Regimen, Apicius, the Sworn Book and the gibberish archive
  match hashes recorded by earlier tasks. Dante, Hymns and Dioscorides have no recorded hash.

## Run

Python 3.10.0 standard library, one process, below-normal priority. Research checkout at
`816e49d8`. The solver was not run.

```
t1266_blind.py DL blind.json
t1266_fetch.sh SRC
t1266_recount.py exact REPO DL SRC LOG results/t1266
t1266_recount.py draws REPO DL SRC LOG results/t1266
t1266_compare.py REPO DL SRC LOG results/t1266
```

All exit 0. The recount and compare ran twice, and `exact.json`, `draws.json`, `checks.csv` and
`unstated.csv` are byte-identical (`run.log`). One run takes 3 minutes for the exact tests and
about 30 for the draws.
