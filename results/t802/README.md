# T802: do the gap-flagged producers beyond T797's four read IT2a's own gap marks?

Call: **for 24 of 33 findings the IT2a arm reads IT2a's own `<->` marks; 9 findings rest on ZL's gaps alone.** Code audit only: no score, gate or solver was run, and `findings.csv` is untouched. Plan: [plan.md](plan.md). Script: `scripts/t802_audit.py`. Per-item table: [items.csv](items.csv). Checks: [checks.json](checks.json).

## Counts

T793 flags 37 findings (F888). Four are T797's (F811, F814, F864, F870). The other 33 come from 26 producing tasks.

| Class | Findings | Count |
|---|---|---:|
| IT2a arm on IT2a's own `<->`, loader reads the file given | F337 F343 F350 F353 F382 F383 F389 F391 F434 F467 F496 F498 F507 F513 F514 F516 F518 F809 F824 F828 F840 F871 F876 | 23 |
| Mixed: own marks for items 2, 4, 6, 8; gap turned into a space for items 1, 3, 5, 7 | F462 | 1 |
| IT2a words read at ZL's gap positions | F822 | 1 |
| No IT2a arm, or IT2a only partly present | F361 F454 F478 F790 F818 F833 F855; F829 (sweep on ZL3b openers; IT2a only in a beside regate) | 8 |
| Total | | 33 |

Rests on ZL's gaps alone (no IT2a arm, or IT2a read at ZL's positions): **9** findings, F361, F454, F478, F790, F818, F822, F829, F833, F855 (list below). The other 24 have an IT2a arm that reads IT2a's own marks wherever it uses a gap.

## Loaders the own-marks arms use

| Loader | Used by | First IT2a gap per line against T793's literal alignment |
|---|---|---|
| `t328_gap_junction.lines` (L1) | T328, T343, T348, T357, T374, T375, T380, T410, T414 (items 2, 4, 6, 8), T691, T730, T736 (through T721), T738, T763, T779 | 4,023 paragraph lines: 4,005 agree, 18 differ by one (the loader drops unreadable `?` words, T793 counts them), 0 one-sided. Same as T797. |
| `t434_load.vlines` (L2) | T434 c, e, o; T439 c, c2, c3, c4, d | 4,117 lines: 4,117 agree, 0 differ. On the clean P0/P1 lines T434 and T439 use: 3,894 of 3,894 agree. All 636 T793 lines are covered. |
| `t418c_short_line_end.full_lines` (L3) | T422f (not in the flagged set; F478's producer, T422b, uses `full_lines` on ZL only) | 4,023 lines: 4,023 agree, 0 differ. It keeps unreadable tokens, so the 18 off-by-one lines agree. |

All three build the gap flag from `<->` in the file they are given (`t328_gap_junction.py:20`, `t434_load.py:26`, `t418c_short_line_end.py:41`). The IT2a arm passes IT2a-n.txt to them. `t414_load.lines_any` is the exception: it turns `<->` into `.` (`t414_load.py:28`, `:52`), so it reads no gap.

The check covers the first gap of each line, as the issue asks. Later gaps are not compared.

## Findings on ZL's gaps alone, with T793's change counts

Changed / original, by T793 edition (`results/t793/flagged.csv`). These count how far each other reading moves ZL's frozen units, not an arm's own units.

| Finding | Task | Why ZL alone | IT2a | CD2a | RF1b-e | Sample |
|---|---|---|---:|---:|---:|---|
| F361 | T339 | opens ZL3b only (`t338_339.py:21`, `:96`) | 38 / 214 | 105 / 214 | 28 / 214 | junction-B, screen |
| F454 | T389 | ZL3b only (`t389_panel.py:40`, `:62-64`) | 132 / 732 | 407 / 732 | 108 / 732 | junction, panel |
| F478 | T422b | ZL3b only (`t422b_stem_squeeze.py:99`) | 107 / 578 | 322 / 578 | 105 / 578 | stem-space, input |
| F790 | T646 | ZL arm and GC arm; GC flags set at ZL-or-IT2a loci, splitting nothing (`t646_run.py:6-9`, `t442_load.py:21-26`) | 132 / 732 | 407 / 732 | 108 / 732 | junction, panel |
| F818 | T729 | gap loci taken from ZL (`t729_marks.py:28`); IT2a read at them (`:40`) | 149 / 452 | 298 / 452 | 140 / 452 | double, reference |
| F822 | T732 | pairs are ZL's; IT2a words read at ZL's indexes (`t732_transfer.py:4`, `:129-131`) | 42 / 172 | 116 / 172 | 32 / 172 | mapped, input |
| F829 | T739 | sweep runs on ZL3b's line openers (`t739_gate.py:119-121`) | 149 / 452 | 298 / 452 | 140 / 452 | double, control |
| F833 | T734 | GC replaces ZL in T646's jobs (`results/t734/README.md:37`) | 132 / 732 | 407 / 732 | 108 / 732 | junction, panel |
| F855 | T757 | ZL variants only (`t757_edits.py:1`, `t757_rows.py:1`) | 132 / 732 | 407 / 732 | 108 / 732 | junction, panel |

F822 also has changes of 4 / 120 (IT2a), 82 / 120 (CD2a) and 16 / 120 (RF1b-e) on its three-reading subset (`mapped-three`). F478 also has margin 206 / 477 (CD2a). Full rows: [zl_alone.csv](zl_alone.csv).

Qualifiers:
* F829 is the weakest entry. The T793 flag sits on the 452-pair "control" sample, but the quantity F829 reports (a binomial plant's power over line-opener subsets) does not use a gap. IT2a enters only through T736's groups in a beside run (`t739_gate.py:183-188`).
* F818 is a blocked finding. It asks whether GC2a marks gaps where ZL does.
* F833's item 7 compares word coupling, which reads gaps as spaces. The ZL gap flags matter only for the panel rows it reruns.
* F790's IT2a rows in the T646 table come from T414, T636 and T635 runs, not from a T646 IT2a run (`t646_run.py:6`).

## Not found

* No docstring disagreed with its code. T422b's "Data: ZL only" (`:9`) is borne out by `:99`. T646's "IT2a is never swapped" (`:6`) is borne out by `:173`.
* None of the 24 own-marks arms uses a gap list from ZL.

## Not run

* No score, gate or solver. The own-marks arms' logged IT2a values stand.
* Whether F822's IT2a rows (read at ZL's positions) would change if IT2a's own first gaps picked the pairs: that is a new unit set with no producer behind it, as T797 held for "beside". Held for the coordinator.

## Per-item table

File and line references for every claim; evidence column and notes are in [items.csv](items.csv).

| Finding | Task | Producer (finding's own) | IT2a arm | Gap source | Loader | File:line chain | T793 IT2a changed |
|---|---|---|---|---|---|---|---|
| F337 | T328 | t328_gap_junction.py | yes | IT2a's own `<->` | L1 | t328_gap_junction.py:12-30 lines(path): '<->' -> GAP (:20), flag on the next word (:25-26); main reads src = argv[5] (t328_gap_junction.py:89-90) | 132/732 (junction) |
| F343 | T343 | t343_stem_columns.py | yes | IT2a's own `<->` | L1 | t343_stem_columns.py:65 lines(repo / src); first gap per line :21 (same indexing as T797's t343_stem_columns.pairs) | 149/452 (double) |
| F350 | T348 | t348_vertical_avoid.py | yes | IT2a's own `<->` | L1 | t348_vertical_avoid.py:62 lines(repo / src) | 149/452 (double) |
| F353 | T357 | t357_null_audit.py | yes | IT2a's own `<->` | L1 | t357_null_audit.py:77 lines(repo / src) | 149/452 (double) |
| F361 | T339 | t338_339.py | no | ZL3b only | - | t338_339.py:21 opens voynich_20261028/data/ZL3b-n.txt (flagged_rows); t338_339.py:96 T.zl_lines(repo) is ZL's; no src argument, no IT2a | 38/214 (junction-B) |
| F382 | T374 | t374_end_knows.py | yes | IT2a's own `<->` | L1 | t374_end_knows.py:99 lines(repo / src) | 125/701 (after-form) |
| F383 | T375 | t375_final_forms.py | yes | IT2a's own `<->` | L1 | t375_final_forms.py:94 lines(repo / src) | 125/701 (after-form) |
| F389 | T380 | t380_reset_without_forms.py | yes | IT2a's own `<->` | L1 | t380_reset_without_forms.py:47 J.lines(repo / src) | 132/732 (junction) |
| F391 | T375 | t375_final_forms.py | yes | IT2a's own `<->` | L1 | t375_final_forms.py:94 lines(repo / src) | 125/701 (after-form) |
| F434 | T410 | t410_gap_split.py | yes | IT2a's own `<->` | L1 | t410_gap_split.py:59-60 lines(repo / voynich_20261028/data/IT2a-n.txt) for k='IT' | 132/732 (junction) |
| F454 | T389 | t389_panel.py (+t389_explore.py) | no | ZL3b only | - | t389_panel.py:40 ZL = ZL3b-n.txt; :62-64 zl_lines(repo), J.lines(repo / ZL); no IT2a string anywhere in t389_panel.py or t389_explore.py (explore.py:11 uses P.voynich()) | 132/732 (junction) |
| F462 | T414 | t414_load.py, t414_p12.py, t414_p1b.py, t414_boot.py | yes (mixed) | own `<->` for items 2, 4, 6, 8; gaps discarded for items 1, 3, 5, 7 | L1 (boot) / - | items 1, 5, 7: TL.use('IT2a') (t414_p12.py:128, t414_p1b.py:49) swaps in t414_load.lines_any, which turns '<->' into '.' (t414_load.py:28,52), so no gap is read. Items 2, 4, 6, 8: t414_boot.py:47-49 L_by_quire reads G.lines(TL.path(repo,'IT2a')) = t328_gap_junction.py:12-30 lines(path): '<->' -> GAP (:20), flag on the next word (:25-26) | 132/732 (junction) |
| F467 | T414 | t414_bh.py | yes | IT2a's own `<->` | L1 | t414_bh.py:53-54 for var in ('ZL','IT2a'): lines(TL.path(repo, var)); TL.path = t414_load.py:17 -> IT2a-n.txt | 122/686 (before-form) |
| F478 | T422 | t422b_stem_squeeze.py | no | ZL3b only | - | t422b_stem_squeeze.py:99 full_lines(.../ZL3b-n.txt); docstring :9 'Data: ZL only' is borne out by the call; records(ZL) :99 | 107/578 (stem-space) |
| F496 | T434 | t434c_restart_after_stem.py | yes | IT2a's own `<->` | L2 | t434_load.py:17-41 vlines(repo,'IT2a'): '<->' -> GAP (:26), gapb flag per token (:31); t434c_restart_after_stem.py:157 T.vlines(repo, v) for v in ('ZL','IT2a') | 103/599 (clean-after) |
| F498 | T434 | t434e_stem_asymmetry.py | yes | IT2a's own `<->` | L2 | t434_load.py:17-41 vlines(repo,'IT2a'): '<->' -> GAP (:26), gapb flag per token (:31); t434e_stem_asymmetry.py:144 T.vlines(repo, v) | 119/682 (clean-before) |
| F507 | T434 | t434o_q_after_stem.py | yes | IT2a's own `<->` | L2 | t434_load.py:17-41 vlines(repo,'IT2a'): '<->' -> GAP (:26), gapb flag per token (:31); t434o_q_after_stem.py:95 T.vlines(repo, v) | 103/599 (clean-after) |
| F513 | T439 | t439c_stem_neighbors.py | yes | IT2a's own `<->` | L2 | t434_load.py:17-41 vlines(repo,'IT2a'): '<->' -> GAP (:26), gapb flag per token (:31); t439c_stem_neighbors.py:177 T.vlines(repo, v) | 162/953 (neighbor) |
| F514 | T439 | t439d_fit_before_stem.py | yes | IT2a's own `<->` | L2 | t434_load.py:17-41 vlines(repo,'IT2a'): '<->' -> GAP (:26), gapb flag per token (:31); t439d_fit_before_stem.py:72 T.vlines(repo, v) | 209/525 (fit) |
| F516 | T439 | t439c3_curve_ban.py | yes | IT2a's own `<->` | L2 | t434_load.py:17-41 vlines(repo,'IT2a'): '<->' -> GAP (:26), gapb flag per token (:31); t439c3_curve_ban.py:63 T.vlines(repo, v) -> N.tokens | 103/599 (clean-after) |
| F518 | T439 | t439c2_pre_stem_checks.py, t439c4_length_check.py | yes | IT2a's own `<->` | L2 | t434_load.py:17-41 vlines(repo,'IT2a'): '<->' -> GAP (:26), gapb flag per token (:31); t439c2_pre_stem_checks.py:84 and t439c4_length_check.py:58 T.vlines(repo, v) | 119/682 (clean-before) |
| F790 | T646 | t646_run.py, t646_explore.py | no | ZL3b (GC arm: line flags at ZL-or-IT2a gap loci) | - | t646_run.py:6 'IT2a is never swapped'; :173 files[inside] = GC file or ZL3b; GC arm's flags come from t442_load.py:21-26 gap_loci = union of ZL3b and IT2a loci, set after the line's last word, 'splits nothing' (t646_run.py:8-9, :117-130). t646_explore.py reads IT2a only for items 7b, 1b (gap replaced by '.', t646_explore.py:38) | 132/732 (junction) |
| F809 | T691 | t691_hands.py | yes | IT2a's own `<->` | L1 | t691_hands.py:33-37 path = dl/ivtff/{name}-n.txt; self.L = J.lines(self.path); READINGS ZL3b, IT2a (:23) | 132/732 (junction) |
| F818 | T729 | t729_marks.py | no | ZL3b loci; IT2a read at them | - | t729_marks.py:28 gap = {k for k,t in zl.items() if '<->' in t}; IT2a enters only at :40 di = word-count difference at ZL's gap loci | 149/452 (double) |
| F822 | T732 | t732_transfer.py (t732_rows.py) | yes (at ZL's positions) | ZL positions | - | t732_transfer.py:4 'the gap positions are ZL's'; :129-131 pairs = T.rows_of(lines(ZL3b-n.txt)); :129 token_words(IT2a-n.txt) read at ZL's (line, word) indexes; :140-153 mapped() keeps a pair if token counts match | 42/172 (mapped) |
| F824 | T736 | t736_groups.py | yes | IT2a's own `<->` | L1 | t736_groups.py:91 T.reading_rows(dl, name); t721_post.py:140-141 lines(dl/ivtff/{name}-n.txt) = t328_gap_junction.py:12-30 lines(path): '<->' -> GAP (:20), flag on the next word (:25-26) | 149/452 (double) |
| F828 | T738 | t738_gaps.py | yes | IT2a's own `<->` | L1 | t738_gaps.py:199-206 load(): path = dl/ivtff/{name}-n.txt for READINGS ZL3b, IT2a; own read(path) :55-72 checked equal to t328 lines :205-206 | 78/407 (segment-last-A) |
| F829 | T739 | t739_gate.py | partly | ZL3b opener rows; beside units reuse T736's IT2a groups | - | t739_gate.py:119-121 load_margin = T.rows_of(lines(ZL3b-n.txt))[2] (line openers; no IT2a); IT2a appears only in run_regate :183-188 via t736_groups.reading_groups (own marks, as F824) | 149/452 (double) |
| F833 | T734 | t734_joined.py, t734_rows.py | no | ZL3b (GC replaces ZL) | - | t734_rows.py:15-27 joined_file edits a GC file; t646_run.py's jobs run with GC in ZL's place; t734_joined.py:162 names = ZL, IT2a, GC2a are the item-7 samples (word-level, gaps read as '.') | 132/732 (junction) |
| F840 | T730 | t730_nosplit.py | yes | IT2a's own `<->` | L1 | t730_nosplit.py:101 load(): lines(dl/ivtff/{name}-n.txt) for READINGS ZL3b, IT2a (:26) | 15/47 (unsplit) |
| F855 | T757 | t757_*.py | no | ZL3b variants | - | t757_edits.py:1 'Generate and audit local ZL variants'; t757_rows.py:1 runs T734's jobs on one frozen ZL variant; grep IT2a in t757_* = 1 hit (t757_split.py:28, a string split of T434g's posted result) | 132/732 (junction) |
| F871 | T779 | t779_lead.py | yes | IT2a's own `<->` | L1 | t779_lead.py:88 read() = lines(dl/ivtff/{name}-n.txt); READINGS ZL3b, IT2a (:37); pool flag 'not next to a gap' uses that reading's own flags | 28/181 (after-ch-sh) |
| F876 | T763 | t763_units.py, t763_report.py | yes | IT2a's own `<->` | L1 | t763_units.py:369-375 for name in ZL3b, IT2a: legacy.lines(path) checked equal to its plain and numeric readers | 132/733 (numeric) |
