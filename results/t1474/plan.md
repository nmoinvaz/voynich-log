## T1474 plan: independent recount of T412b (written before any count)

### Read so far
Allowed: `results/t412b/t412b.md`, T412's row in `tasks.csv`, F444, issue #1077.

Also seen, from a `tasks.csv` / `findings.csv` / `STRUCTURE.md` search and file listings:
rows T438, T854, T860, T1475; findings F443, F445-F447; the T412 line in `STRUCTURE.md`;
the file names in `results/t412b/` (logs not opened); `results/t054.md`, `results/t068.md`
and the T032-T230 task rows that name Timm or Naibbe.
T860's row states two things about T412b's agreement count: one i run per word with an
identical remaining frame, and lengths capped at four. No T412b script or log was opened.

Code read in earlier tasks: t709_spaces, t709_boot, t646_explore, t646_run, t637_openings,
t653_agreement, t659_final, t442_load, t442_ivtff, t368_agreement, t362_square,
t347_design_sweep, t325_oddity_screen, t130_133, anomaly_map, mx, vx,
scorecard/song_check, T413a and T413c code, and handover notes for T1341-T1436.
None is T412b's script.

### Data
| Text | File |
|---|---|
| ZL, IT2a | `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt`, `IT2a-n.txt` |
| Latin, Italian, German | `~/Source/voynich-log/dl/bible/*.xml`, verse `<seg>` text |
| Timm generator | `~/Source/voynich-research/voynich_phase6/data/timm_generated_text.txt` |
| Naibbe cipher | `~/Source/voynich-research/voynich_20261028/controls/generated/naibbe_ciphertext.txt` |

### Parse (own choices where the report is silent)
1. IVTFF: page variable `$L` gives A or B; pages without it are left out of A/B cells.
2. Lines: paragraph loci only (type P).
3. Text: comments removed; `<->` splits words; other `<...>` tags removed; `[a:b]` takes
   `a`; braces removed and their letters kept; split on `.` and `,`; a word with any
   character outside a-z is dropped.
4. Bible: verses in file order, lowercased, words are runs of letters. From the first
   word on, each ZL line (all pages, file order) takes as many words as it holds.
   Pages are ZL pages.
5. Naibbe: groups in file order poured into ZL lines the same way, until they run out.
6. Timm: lines not starting with `#`, a page is 29 lines.
7. Run: maximal run of the letter (e, i; Latin r s l; Italian l t s c; German l t n) in a word.
8. Length: capped at 4. Frame: the word with that run replaced by `*`.

### Statistics
- H = plug-in entropy of length in bits. I = H - H(length | frame).
- Null: lengths shuffled among the runs of one page, within the group (text, letter, A or B).
- R = (I - mean null I) / H. Own draws: 1000 shuffles.
- Interval: half the pages drawn without replacement, R recomputed with 20 shuffles;
  R ± 1.96 sd over 100 draws. Five such blocks; ends are block means.
- Redraw controls: each Latin r run (all, or each with probability .5) gets a length
  drawn from the pooled r lengths. 100 redraws, each R with 100 shuffles; report the mean.
- Controls pass if free <= .05, every natural R >= .5, and free < half < lowest natural.
- Reading per cell and transcription: counted if R <= half-redrawn R; spelled if R >=
  lowest natural R; else partly free. A Voynich call needs ZL and IT2a to agree.
- Agreement: lines matched by locus, words aligned with `difflib` on the form with e and i
  runs collapsed. Per letter, pairs where each word has exactly one run of it and the
  same frame. Value: share whose lengths differ, over A and B and other pages together.
- Exploratory: excess I(length; X | frame) in bits, 500 shuffles of length within frame,
  z = (observed - null mean) / null sd. X = line's last word; next word's first glyph;
  previous word's last glyph (both within the line); page.
- T412b2 "common frames": frames with at least 10 runs in the group.

Seeds are fixed. No value may depend on set or dict order; hash seeds 0 and 4 are compared.

### Rows that decide
Every row of the control table and the Voynich table (runs, length shares, R, both
interval ends, reading), the transcription check, the control gate and the calls, and
F444's key numbers.

Checked but not deciding: the exploratory table, the T412b2 common-frame values, and
F444's caveat counts 52 / 19 / 71 (from T860).

### Tolerances
- Exact (runs, shares, aligned words, disagreement rate, calls, gate): equal at the
  printed precision.
- R: |difference| <= 4·sqrt(SE_t² + SE_o²) + .0005. SE_o = sd(null I) / H / sqrt(own
  shuffles); SE_t = SE_o·sqrt(own shuffles / 100).
- Interval ends: same rule. SE_o = sd of the block ends / sqrt(5); SE_t =
  SE_o·sqrt(500 / target draws), target draws 100 until the code is read.
- Redraw rows: SE_t = sd of R over redraws (one target draw), SE_o = that sd / 10,
  plus .0005.
- Exploratory bits: as R, in bits, plus .00005. z: SE = sqrt((1 + z²/2) / draws) on each
  side, plus .05.
- A share or p at 0 or 1 in either run: SE from the pooled value,
  sqrt(pbar(1-pbar)/n), pbar = (hits_t + hits_o + 1) / (n_t + n_o + 2).
- After the code is read, target draw counts replace the 100 assumed above.

### Decision
supported: every deciding value matches and the control outcomes and calls follow.
refuted: a deciding value fails under the reviewed code's convention, shown as a case.
undecided: a check cannot run.

First the counts above are committed. Then T412b's code is read; each step this plan got
differently goes to `unstated.csv`, and the verdict is judged under the code's convention.

### Departures from the issue text
The issue names surface-laptop-4 and Python 3.10. The coordinator assigned this Mac with
`python3.14 -I -B` at `nice -n 10`, one process.
