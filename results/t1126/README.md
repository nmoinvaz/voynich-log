# T1126: independent recount of T442 part f (T439e on GC2a)

**Verdict: supported.** Every exact value reproduces, and every draw-based value falls within 3 SD of my own-seed
draws. Under T442's own seed my code returns the published digits.

Two cautions come with it. The plan alone does not determine the 148 paragraphs (section "Blind recount"). The
published "supported" label for T442f is seed-sensitive: 140 of 200 of my own-seed draws give it, 48 give undecided
and 12 fail a control.

Rule, scope and order are in `plan.md`. Review of T442 part f only. Python standard library only. `stage1.sha256`
fixes the blind outputs before any reviewed script was opened. Nothing is committed (no credentials).

## Results

Exact values (no draws):

| Quantity | Published | Recount |
|---|---:|---:|
| GC2a held-out B paragraphs / pages | 148 / 57 | 148 / 57 |
| shared with ZL (T439b set + T439e set) | 131 (97 + 34) | 131 (97 + 34) |
| in neither ZL set | 17 | 17 |
| IT2a overlap (T439b set / T439e set) | 115 / 9 | 115 / 9 |
| share of last lines with fill in [.4, .7) | .534 | .534 (79 of 148) |
| full last lines (fill >= .9) | .169 | .169 (25 of 148) |
| pipeline control: ZL held-out paragraphs / pages | 75 / 47 | 75 / 47 |
| pipeline control: IT2a held-out paragraphs / pages | 14 / 11 | 14 / 11 |
| pipeline control: ZL / IT2a T439b sets | 273 / 344 | 273 / 344 |

Draw-based values. They depend on the own-word pour (word shuffle, line-width jitter), the plant draws and the
bootstrap. My code with T442's seed (4396) gives all of them to 3 decimals. With my own seeds (200 replicates, each
a full 1,000-bootstrap run; the SD is one run's spread):

| Quantity | Published | Own-seed mean | SD | z | Same seed 4396 |
|---|---:|---:|---:|---:|---:|
| H, Voynich GC | +.218 | +.220 | .028 | -0.08 | +.218 |
| H interval low | +.126 | +.123 | .030 | +0.11 | +.126 |
| H interval high | +.308 | +.318 | .028 | -0.36 | +.308 |
| pour share | .316 | .314 | .028 | +0.09 | .316 |
| plan plant H (bar) | +.086 | +.104 | .016 | -1.17 | +.086 |
| plan plant low / high | +.062 / +.110 | +.075 / +.136 | .013 / .019 | -0.99 / -1.40 | +.062 / +.110 |
| second pour H | -.007 | -.001 | .016 | -0.37 | -.007 |
| second pour low / high | -.035 / +.024 | -.032 / +.030 | .017 | -0.19 / -0.35 | -.035 / +.024 |

`checks.csv` holds every check. No check fails, so there are no failing file:line cases. Plan defects carry
file:line of the reviewed code that fixes the step.

H to 3 decimals is not exact in the strict sense. The pour share, and so H, depends on draws. It reproduces to 3
decimals only under T442's seed. Under independent seeds it matches within 3 SD. The Voynich share .534 is exact.

## Verdict stability across own-seed draws (descriptive)

| Outcome among 200 draws | Count |
|---|---:|
| controls pass, H CI lower > bar: supported | 140 |
| controls pass, CI straddles bar: undecided | 48 |
| controls pass, CI upper < bar: refuted | 0 |
| a control fails (second pour CI excludes 0 in all 12; plan plant never) | 12 |

The published run sits where H's interval low (+.126) clears its bar (+.086) by .040. One run's SD is .030 on the
low end and .016 on the bar. H stays positive in every draw (+.147 to +.294, mean +.220; smallest interval low +.045). The "supported" label,
which needs the interval to clear the bar, holds in about 70% of draws. The published plant bar (+.086) is also
at the low end of my draws (mean +.104).

## Blind recount (stage 1)

From the published text only (paragraph = `<%>` to `<$>` on one page, B = `$L=B`, 3+ lines, fill = last line over
mean of the others), I could not rebuild the population. The text says "uncertain reading", which GC2a-n does not
mark in one way. Readings I tried, on GC: only `?` gives 3 paragraphs; `?` or `,` gives 385; the same readings on ZL
(published 75) give 82 and 376. None gave 148, 75 or 273. `stage1_blind.txt` has the table. The plan is
underdetermined at this step. The count is recoverable only from the reviewed code.

## Unstated steps (plan defects, not failing checks)

Judged under the reviewed code's convention. Effect is on the 148 unless noted.

| Unstated step | Reviewed code's convention | file:line | Effect measured here |
|---|---|---|---|
| What "uncertain reading in GC" means | A line is clean if every token is plain a-z after the learned v101 to EVA table. Unmapped units give `?`. Of the 148 paragraphs, 3 hold a native `?`, 69 an `@nnn;` code, 76 only letters the table maps to `?` | `scripts/t434_load.py:33,36`; `scripts/t442_ivtff.py:63-73` | The held-out set is the set of paragraphs with a glyph the learned table cannot map, mostly not a transcriber's uncertainty mark. The summary's wording "uncertain reading" misdescribes it |
| v101 to EVA table | Learned by EM alignment against ZL and IT2a, not quoted from Claston or Zandbergen; read from `results/t442/t442b_tables.json` | `scripts/t442_load.py:29-35` | Widths in native v101 units give the same 79 of 148 in [.4, .7) |
| Width unit | EVA characters of every token as rendered (unclean tokens included), plus one per space; `,` is a space | `scripts/t434_load.py:28,56-58` | See above |
| Drawing gaps in GC | GC has none. A GC line counts as gapped when ZL or IT2a gives its (page, locus number) a gap mark with a token after it. GC and ZL locus keys coincide for 4,116 of 4,116 kept lines | `scripts/t442_load.py:21-25`; `scripts/t442f_t439e.py:45` | Without the exclusion: 170 paragraphs, not 148. A mark counted anywhere in the line (not only before a token) changes nothing (652 loci either way) |
| ZL `<~>` and `<->` | The loader's gap flag is `<->` only. `<~>` is stripped and its neighbors merge into one token (6 ZL loci); `gap_loci` treats both as gaps | `scripts/t434_load.py:26,28`; `scripts/t442_load.py:25` | None on the counts here (overlap matches) |
| Lines with no plain token | Dropped before paragraphs are built, so a paragraph can lose lines | `scripts/t434_load.py:34` | 3 of 4,119 GC P loci |
| Paragraph type | Only `P0` lines. A paragraph whose last line is another type (for example `Pt`) never has an end mark on its last P0 line and is excluded | `scripts/t434i_page_end.py:46`; `scripts/t439e_half_line_holdout.py:43` | 14 GC B paragraphs of 3+ lines end on such a line and are out |
| Overlap key | (page, first locus number, last locus number), exact match | `scripts/t442f_t439e.py:29-36` | Matches the text; assumes the same locus numbering, which holds here |
| Own-word pour | Words of clean P0 lines shuffled once; jitter `uniform(0, mean length + 1)` on each line width; first 20,000 words set the length scale; five seeds `base + 17k` pooled; pours under 3 lines dropped (734 of 740) | `scripts/t434l_widows.py:60-82`; `scripts/t439e_half_line_holdout.py:71-75` | No exact null mean exists. The pour share is draw-based, 5 seeds x 148 paragraphs |
| Plan plant | Last lines of 1-3 words extended to a target drawn from pour 4+-word last lines, scaled by the paragraph's median | `scripts/t439b_paragraph_end_mass.py:84-99` | Bar +.086 under T442's seed, +.104 mean over own seeds |
| Bootstrap | Percentile ends `int(.025 n)` and `int(.975 n) - 1`; one shared RNG across plant, null, Voynich and full-line rows | `scripts/t439e_half_line_holdout.py:64-68` | Part of the draw-based spread |
| "H to 3 decimals" as exact | H uses the pour share, so it is exact only under a fixed seed | rule of this task | Reported both ways above |

## Method and order

1. `plan.md` written before any count.
2. Stage 1 (`scripts/t1126_a_blind.py`): blind recount from the published text; outputs hashed in `stage1.sha256`.
3. Stage 2: reviewed scripts read for the unstated steps. `scripts/t1126_b_recount.py` is my own code following
   their conventions. Controls first: ZL and IT2a populations and T439b sets reproduce before GC is scored.
4. `scripts/t1126_c_unstated.py`: effect of each unstated step (exploratory, chosen after seeing the recount).
5. `scripts/t1126_d_checks.py`: `checks.csv`, `table.md`.

Rerun (each twice, outputs byte-identical):

    cd ~/v/vr
    nice -n 10 python3 -I -B ~/w729/scripts/t1126_a_blind.py ~/w729/dl ~/w729/results/t1126
    nice -n 10 python3 -I -B ~/w729/scripts/t1126_b_recount.py . ~/w729/dl ~/w729/results/t442/t442b_tables.json OUT 200
    nice -n 10 python3 -I -B ~/w729/scripts/t1126_c_unstated.py . ~/w729/dl ~/w729/results/t442/t442b_tables.json OUT
    python3 -I -B ~/w729/scripts/t1126_d_checks.py RUN UNSTATED.json OUT

`run1` / `run2` and `c1` / `c2` are the two runs. `cmp` shows each pair identical, and so is `checks.csv` from both.

## Limits

* The EVA table was used as the reviewed run's data file, not rebuilt. A different table would change widths and
  the held-out set; native-unit widths do not change the share in [.4, .7).
* Same paragraphs as ZL's: 131 of 148, as T442 states. This confirms the numbers, not that the hump holds on
  unseen paragraphs.
* Mean-width fill, band [.4, .7) and the pour design are T439e's; they were not reviewed here.
