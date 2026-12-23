## T1456: recount of T413c (issue #1059)

**Verdict: refuted**, on one figure in F439's text. F439 says the planted control is "a planted
1.6-point drift". The drift that was planted moves the `i` share, bottom minus top, by 2.37 points
on A and 2.01 on B.

T413c's computed results all reproduce. 68 of 70 checks pass, and the two failures are that figure
on each layout. The call (no consistent drift on A or B) and both controls stand.

### The failing case (findings.csv:440)

| Layout | `i` share, bottom - top, Latin | planted | planted less unplanted | F439 |
|---|---:|---:|---:|---:|
| A | +1.06 | +3.43 | 2.37 | 1.6 |
| B | -0.48 | +1.54 | 2.01 | 1.6 |

No script of T413 computes 1.6. `drift.csv` holds five readings of the drift's size on both
layouts. They run from 0.45 to 2.37 points, and none rounds to 1.6.

The effect: the control shows that the test catches a drift of about 2.0 to 2.4 points. It does not
show that it catches one of 1.6.

The plan made every number in F439 deciding, before any count. The issue's hypothesis does not list
this figure. Without it, every deciding value matches.

### Report table

Every row matches to the last printed digit: pages, S, p, word length difference and its p, and the
four glyphs with their t (`checks.csv`, `values.tsv`). The p values match exactly because the
reviewed seed and call order were adopted.

| Text | Layout | Pages | S | p |
|---|---|---:|---:|---:|
| Latin | A | 60 | 18.6 | .5745 |
| Latin | B | 66 | 17.8 | .6333 |
| Planted | A | 60 | 48.5 | .0022 |
| Planted | B | 66 | 79.0 | .0002 |
| ZL | A | 60 | 15.7 | .7235 |
| ZL | B | 66 | 29.4 | .1438 |
| IT2a | A | 58 | 18.2 | .5999 |
| IT2a | B | 66 | 35.6 | .0618 |

### Blind pass

`blind.tsv` was committed and pushed before T413c's script or log was opened. Its page counts were
77 / 72 (ZL) and 74 / 70 (IT2a), mainly because the report does not say a page needs 4 body lines.
So no S or p matched. The controls still passed and the call was the same: ZL p .83 / .21, IT2a p
.88 / .10, planted .0002 on both.

The brace-deleting loader of the issue was not needed. T413c's loader keeps the letters inside
braces.

### Unstated steps

`unstated.csv` lists 13 steps the report leaves open, the reviewed convention for each and what my
blind choice would change. The largest:

| Step | Reviewed convention |
|---|---|
| Page filter | 4 or more body lines |
| Line filter | 3 or more words |
| Words with `?`, `@nnn;` or capitals | dropped whole |
| 20 glyph units | ranked over all words of all paragraph lines, not the inner words of body lines |
| sd in t | divides by n |
| Planted drift | the whole inner word's `e` turns to `i` with probability .3 j/(n-1) |
| Latin units | single letters |

The script's docstring states the two filters and the planted probability. The report states none
of the steps in this table.

### Text slips

- `findings.csv:440`: "1.6-point drift"; the planted drift is 2.37 (A) and 2.01 (B) points.
- `results/t413/SUMMARY.md:11`: "about 1.6 points of one glyph's share", the same figure.
- `early/2026-12-18-scratchpad/t413_close.md:8`: the same sentence.

### Exposure

In earlier tasks the runner had read t709_spaces, t709_boot, t646_explore, t646_run,
t637_openings, t653_agreement, t659_final, t442_load, t442_ivtff, t368_agreement, t362_square,
t347_design_sweep, t325_oddity_screen, t130_133 (zl_lines), anomaly_map, mx, vx and
scorecard/song_check, and the handover notes for T1341 to T1436, which state parse conventions.
None of these is T413c's script, and T413's code was not recalled from any of them.

Read after the blind push: `scripts/t413c_page_session.py`, the functions it imports (`lines`,
`pour`, `bible_u`, `clean`, `vx.glyphs` and its token pattern), `results/t413c/run.log`, and the
lines of T413's summaries that mention 1.6.

### Run

macOS, Python 3.14.10, standard library, one process at nice 10. The issue names another machine
and Python 3.10. The reviewed script reads `voynich_20261028/data/`, which is not in the repository;
this recount used the files below.

| File in `~/Source/voynich-log/dl` | sha256, first 16 |
|---|---|
| `ivtff/ZL3b-n.txt` | `bf5b6d4ac1e3a51b` |
| `ivtff/IT2a-n.txt` | `7f27a8b0feed8f6d` |
| `bible/Latin.xml` | `5bba9f75c06858a2` |

| Command | Exit |
|---|---:|
| `nice -n 10 python3.14 -I -B scripts/t1456_recount.py > results/t1456/blind.tsv` | 0 |
| `nice -n 10 python3.14 -I -B scripts/t1456_reviewed.py` | 0 |

Each was run twice. `cmp` found `blind.tsv`, `values.tsv`, `checks.csv`, `unstated.csv` and
`drift.csv` identical between runs.
