# T1839 plan: a weak joining step on a stricter chart

Issue #1447. Written and committed before any value it judges was computed.

This is a build task. It generates our own cipher text and decodes nothing in the manuscript. The verdict below is
about the model only.

This is not a blind design. The issue was written after T1835 (no step) and T1836 (steps at strength .5 and 1) showed
their values.

## Settings

T1836's harness (`scripts/t1836_scribe.py`, imported unchanged), **joining arm only**, no ending table, at **4
tables** and run-together rate **f .08**. Its joining chart is unchanged:

| Class of the last glyph | y | n | l | r | other |
|---|---|---|---|---|---|
| First glyph written | e | sh | e | q | d |

Each written word after a line's first glyph takes the chart's glyph before its table spelling with probability j.
The reader holds the tables, both charts and j.

## Grid

| Setting | Values |
|---|---|
| Joining strength j | .05, .10, .15, .20 |
| Chart strictness q in B | .80, .90 (A at 5/7: .571, .643) |

Eight cells. Only these can be chosen.

Beside them, never candidates:

| Name here | Tables | q | Step | Where run |
|---|---:|---:|---|---|
| T535's cell | 6 | .70 | none | fit and held out |
| T1835's cell | 4 | 1.00 | none | fit and held out |
| T1836's cell | 4 | .50 | j .5 | fit and held out |
| No step, q .80 and q .90 | 4 | .80, .90 | none | fit only |

The last row is this plan's addition. It is the same chart without the step, so the step's own effect can be read.

## Data

- Layout and manuscript values: `ZL3b-n.txt`, read as T1835 reads it (`voynich_20261028/data/` in REPO). It is
  byte-identical to `dl/ivtff/ZL3b-n.txt`, SHA-256 `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`.
  The control stage checks both.
- Plaintext: Latin Bible (`Latin.xml` in BIBLES), the first 60,000 words; 56,000 letters used.
- Unit of a text: one section (A or B) written in the manuscript's page and line skeleton.

## Seeds

| Use | Seeds | Section | Cells |
|---|---|---|---|
| Positive control | 700 | B | T1836's cell |
| Other controls | 690 | B | below |
| Fit | 690-692 | B | the 8 grid cells and the 5 beside them |
| Held out | 700-704 | B and A | chosen cell, T535's, T1835's and T1836's cells |

The positive control writes one seed 700 text before the choice. It is T1836's committed text, not a grid cell. No
grid cell is run on seeds 700 to 704 before the fit grid and the chosen cell are committed.

## Statistics

Scored as T1836 scores them (`t1836_scribe.score_text`):

- The 12 traits of T448 and the misses against T535's bands (`scorecard.match`).
- Word types per 10,000 words, singletons, split share over the whole section, h2 (`gates.py`, `h2c`).
- Edge coupling (the T448 trait, with the `gates.py` value beside it), R, word-pair MI, near-repeats.
- Reader: share of letters the fixed key reads back.
- **Whole-word share of the link** (T242, `t215_217_218.prevword`): how much the previous whole word predicts the next
  first glyph beyond its last glyph, as a share of Latin's. Lower means more glyph to glyph. Voynich A 27%, B 18%.
- Step obedience: share of words after a line's first whose first glyph is the chart's glyph.

## Controls

Control 1 runs first; if it fails, nothing else runs. A failure of 1 to 4 is control-failed: nothing is fitted or
scored.

1. **Positive.** B seed 700 at T1836's cell. Every value in `results/t1836/heldout.json` under
   `texts.B_join_j050_n4_q050_seed700` and `extra.B_join_j050_n4_q050_seed700` equal, the line and layout hashes among
   them, and the Voynich B values equal.
2. **Junction measure.** Latin's excess is +.1018 bits and Voynich A and B are 27% and 18% of it.
3. **The levers reach the text.** B seed 690. At q .80, step obedience rises strictly from j 0 to .05 to .20. The line
   hashes of those three texts and of j .05 at q .90 are all different.
4. **Negative.** A text read with a wrong key (T1834's `wrong_key`, seed 1834): under 50% of the letters. Run on j .05,
   q .80 and on j .20, q .90, B seed 690.
5. **Set order.** The texts j .20, q .80 and j .10, q .90, B seed 690, under `PYTHONHASHSEED` 0 to 4. If values and
   Voynich B values are equal under all five, no value depends on set order. Otherwise every cell is reported with the
   spread.

Checks inside the fit and held-out stages, where a difference stops the run:

- T535's, T1835's and T1836's cells equal the values committed in `results/t1836`.
- The two no-step cells equal `results/t1835/fit.json` (`n4_q080`, `n4_q090`).

## Choice rule (fit seeds, B only)

Per grid cell, medians over seeds 690 to 692.

- **Eligible**: every fit text exists and reads at 99% or more, no spelling is shared by two letters in the tables, and
  no revision changes a word edge.
- **Pick**, among eligible cells: fewest median misses on the 12 traits.
- **Tie**: smallest summed distance outside band of edge coupling and word-pair MI. Each band is `max(.25 V, floor)`
  around the Voynich B value V, floor .02 and .01. Distance: `max(0, |x - V| - band) / V`.
- **Second tie** (this plan's choice): smallest summed `|x - V| / V` of the two.
- **Third tie** (this plan's choice): smaller j, then smaller q.

## Verdict rule (this plan's choice; the issue states none)

On held-out B medians of the chosen cell. The bands:

| Value | Voynich B | Band |
|---|---:|---|
| Edge coupling | .225 | .169 to .281 |
| Word-pair MI | .082 | .061 to .102 |
| Whole-word share of the link | 18% | within a quarter of the value, about 14% to 23% |

- **control-failed**: a control fails.
- **undecided**: no eligible cell, or a held-out text of the chosen cell cannot be written or reads under 99%.
- **supported**: all three values are in band, and the cell misses no more traits than T1835's cell.
- **refuted**: edge coupling and word-pair MI are not both in band, and no eligible grid cell has both in band on its
  fit medians.
- **mixed**: anything else.

The share's band is the weakest choice here. The hypothesis says "near the manuscript's" and no band existed for this
measure. The README also states what the rule would say without it.

## Abstain

- No eligible cell: no choice and no held-out run. The grid is reported.

## Repeat

The whole run is done twice. Result files and text hashes must be byte-identical.

## Chosen cell (added after the fit, before any grid cell ran on seeds 700 to 704)

**j .10, q .90.** All eight grid cells are eligible. Three of them, j .05, .10 and .15 at q .90, tie on both of the
issue's criteria: one median miss and no distance outside band. This plan's second tie-break, summed `|x - V| / V`,
picks j .10. The choice is in `fit.json`, with every value of every cell.

| Cell | Reader, lowest | Misses | Edge coupling | Word-pair MI | Outside band | Summed distance |
|---|---:|---:|---:|---:|---:|---:|
| j .05, q .80 | 99.4% | 3 | .140 | .074 | .127 | .469 |
| j .05, q .90 | 99.5% | 1 | .170 | .087 | 0 | .305 |
| j .10, q .80 | 99.4% | 2 | .162 | .066 | .030 | .468 |
| j .10, q .90 (**chosen**) | 99.4% | 1 | .189 | .076 | 0 | .234 |
| j .15, q .80 | 99.4% | 2 | .193 | .057 | .048 | .441 |
| j .15, q .90 | 99.4% | 1 | .214 | .066 | 0 | .246 |
| j .20, q .80 | 99.4% | 3 | .228 | .051 | .128 | .391 |
| j .20, q .90 | 99.5% | 3 | .255 | .058 | .040 | .423 |
| Voynich B | | | .225 | .082 | | |

The 15 fit texts of the cells beside the grid equal their committed values.
