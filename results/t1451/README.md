# T1451 · Recount of T1017's reader census

**Refuted.** The deciding row does not match. T1017 leaves out parsers that in-range scripts
run. No manuscript score was computed and nothing was read or decoded.

[Plan](plan.md) · [Census](census.csv) · [Later additions to it](census_post.csv) ·
[Comparison](compare.csv) · [Count checks](checks.csv) · [Committed fixture](fixture.csv)

## Deciding row

Filing snapshot `27b5db70`, shared readers included. T1017 states it at
`results/t1017/README.md:12`.

| Count | T1017 | Blind | Ruled | T1017 plus omitted shared readers only |
|---|---:|---:|---:|---:|
| Readers | 101 | 115 | 120 | 119 |
| Any join | 100 | 114 | 119 | 118 |
| Drawing or comma | 69 | 81 | 86 | 86 |
| Drawing | 60 | 74 | 77 | 77 |
| Comma | 21 | 20 | 22 | 22 |
| Nonzero | 62 | 75 | 78 | 78 |

- **Blind** is `census.csv` as committed before T1017's tables were opened.
- **Ruled** applies the rulings below, in both directions.
- The last column is the floor. It keeps every T1017 row and adds only the 18 parsers in the
  next table. All six counts still differ, so the verdict does not rest on any open question.

## What T1017 leaves out

Each script is older than T800. Each has its own parser, and an in-range script runs it.
T1017 counts shared readers in this row, so these belong there. Codes are `<->`, `<~>`,
comma, `<$>`: `s` space, `j` join, `d` drop.

| Script | Parser | Codes | Run by |
|---|---|---|---|
| `chant_match.py` | `chant_match.py:28-39` | sjsj | `t883_early.py:18,82-99 runs t043_tallies.py:31` |
| `fold.py` | `fold.py:26-45` | sjsj | `t926_probe.py:148-149` |
| `repeat_screen.py` | `repeat_screen.py:66-79` | sjsj | `t883_early.py:14,99` |
| `t072_uncertain.py` | `t072_uncertain.py:23-30` | sjsj | `t883_early.py:14,99` |
| `t086_087_line_shape.py` | `t086_087_line_shape.py:12-24` | sjsj | `t883_early.py:15,99` |
| `t088_labels.py` | `t088_labels.py:12-16` | sjsj | `t883_early.py:15,99` |
| `t127_129_092.py` | `t127_129_092.py:32-45` | sjsj | `t883_early.py:15,99` |
| `t201_205.py` | `t201_205.py:163-173` | sjsj | `t883_early.py:16,99` |
| `t338_339.py` | `t338_339.py:18-45` | sjsj | `t821_small.sh:18; t883_early.py:16,99` |
| `t414_load.py` | `t414_load.py:20-33` | sjsj, sjjj (option ZL-join) | `t972_run.sh:13 runs t414_p12.py:8` |
| `t418c_short_line_end.py` | `t418c_short_line_end.py:33-56` | sjsj | `t802_audit.py:197` |
| `t434_load.py` | `t434_load.py:17-41` | sjsj | `t802_audit.py:185; t883_later.py:57` |
| `t621_forms.py` | `t621_forms.py:17-35` | sjsj | `t883_early.py:17,99` |
| `t729_marks.py` | `t729_marks.py:20-23` | sjsj | `t821_small.sh:21` |
| `t732_transfer.py` | `t732_transfer.py:33-64` | sjsj | `t821_small.sh:27` |
| `t742_pairs.py` | `t742_pairs.py:52-80` | sjsj | `t811_mapcheck.py:16,68-83` |
| `t762_rerun.py` | `t762_rerun.py:53-83` | sjsj | `t883_later.py:74` |
| `t793_gaps.py` | `t793_gaps.py:32-50` | sssj | `t866_gate.py:106-108` |

Four of the call sites are direct imports by scripts T1017 already lists as consumers:
`t802_audit.py:185,197`, `t883_later.py:57,74`, `t926_probe.py:148-149` and
`t866_gate.py:106-108`.

## Range scripts alone

The two censuses agree here except for one script.

| Count | T1017 | Ruled | Ruled without `t914_recount.py` |
|---|---:|---:|---:|
| Readers | 86 | 87 | 86 |
| Any join | 85 | 86 | 85 |
| Drawing or comma | 52 | 52 | 52 |
| Drawing | 42 | 42 | 42 |
| Comma | 21 | 21 | 21 |
| Nonzero | 50 | 50 | 50 |

`t914_recount.py:32-50` takes the first glyph of the first word. T1017 drops it as "first glyph
only" (`scripts/t1017_census.py:795-796`) but counts `t760_heads.py:33-35`, which takes the first
word. This one is left open.

## Other counts

| Table | Result |
|---|---|
| Reader totals, five rows (`README.md:12-16`) | 19 of 30 cells fail; `checks.csv` lists each script |
| Real marks (`README.md:28-31`) | All 16 mark counts match |
| Joining and nonzero per mark | `<->` matches. `<~>` 60/53 against 77/69, comma 22/21 against 23/22, `<$>` 104 against 123 joining |
| T974 check | All 24 cells match, with positions recounted per locus |
| 1,512 paragraph ends, all terminal | Match |
| 462 files, 12 added, two SHA-256 values | Match |
| Path checks 121, 24, 145 | Match T1017's own census only |
| Finding exposure 48, 22, 2, 80 | Match T1017's own `exposure.csv`; consumer links were not rebuilt |

`t1017_census.py dl --verify` reproduces T1017's tables byte for byte.

The exposure table is built from T1017's reader list. The omitted parsers were not traced into it.

## Disagreements where T1017 is right

| Script | What I had | Source |
|---|---|---|
| `t093_094_145_146_148.py` | Shared reader left out | `t904_core.py:29-38` |
| `t726_labels.py` | Shared reader left out | `t726_labels.py:35-42` |
| `t788_forms.py` | Shared reader left out | `t930_forms.py:88` |
| `t802_audit.py` | Range reader missed | `t802_audit.py:136-139` |
| `t895_lags.py` | Option reader missed | `t895_lags.py:18-25` |
| `t968_compare.py` | Range reader missed | `t968_compare.py:225-229` |
| `t763_units.py` | Second path missed | `t763_units.py:122-125` |
| `t807_findings.py` | Second path missed | `t807_findings.py:57-61` |
| `t808_order.py` | Second path missed | `t808_order.py:141-143` |
| `t857_recount.py` | V3 comma path missed | `t857_recount.py:37` |
| `t815_gate.py` | Counted, though it is decoding work | `t815_gate.py:38-56` |
| `t957_examples.py` | Counted a comma option no caller sets | `t957_examples.py:9,29` |
| `t960_recount.py` | Counted two options no convention sets | `t960_recount.py:10-13` |
| `t855_recount.py` | Counted `comma_keep` as a join; the field is then discarded | `t855_recount.py:28-30` |

## Unstated steps

Every row was needed to get a count. The filed text does not settle it.

| Step | Choice here | What it moves |
|---|---|---|
| What makes an older parser shared | An in-range script runs it, by import, `runpy` or a shell runner | 18 readers |
| Whether a parameter nobody sets is an option | No | `t957_examples`, `t960_recount` |
| A fused word that a later filter discards | Drop for `t855_recount`; T1017's join kept for `t924_recount` V3 | comma codes |
| First word or first glyph readers | Ruled to T1017 for `t760_heads`; `t914_recount` open | 1 reader, 1 nonzero |
| Whether nonzero counts tokens before the first word is picked | Yes, as T1017 does | `t760_heads` nonzero |
| Which call sets a shared reader's frame | The in-range call: `t866_gate.py:156-157` reads `Lz` only, though `t451_label_names.py:22,166-169` reads `Lp`, `Lf`, `Ls` | `t451` nonzero |
| What counts as decoding work | T815 and the other tasks at `scripts/t1017_census.py:789` | `t815_gate` |
| How to build a cell for a parser that reads whole files | Keep the pages with that `$L`, split the joined marks, run the parser on both | nonzero |
| How to classify a parser with a minimum page size | `t790_phrase` needs a longer input than the committed fixture | 1 reader |

## Text slips

- `results/t1017/README.md:12-15` and `findings.csv:1111` (F1110): the reader counts are low, as above.
- `results/t1017/README.md:29-31`: joining and nonzero counts are low for `<~>`, comma and `<$>`.

No other slip was found.

## Departures from the plan

- `census.csv` classifies on a 14-line fixture built here, so that page minimums pass. The
  committed fixture was run afterwards. It agrees on 682 of 688 codes. Four differ only because
  `t790_phrase` returns nothing on so short an input. The other two are the fused fields above, where
  the committed fixture says drop.
- `census_post.csv` holds paths added after T1017's tables were opened.
- `t726_labels`, `t760_heads` and `t914_recount` are classified by reading.
- Cells use the whole file for every parser, including the two audit files for GC parsers.

## Replay

From the worktree root, with `dl/ivtff` present and both commits available. Two runs gave
identical bytes.

```sh
nice -n 10 python3.14 -I -B scripts/t1451_census.py
nice -n 10 python3.14 -I -B scripts/t1451_compare.py
```
