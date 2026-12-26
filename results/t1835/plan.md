# T1835 plan: restore edge coupling in a four-table scribe

Issue #1443. Written and committed before any T1835 value was computed.

This is a build task with no verdict. It generates our own cipher text and decodes nothing in the manuscript.

This is not a blind design. The grid was chosen after T484, T535 and T1834 showed what the two levers do.

## Settings

T1834's scribe (`scripts/t1834_scribe.py`, imported unchanged), which is T535's (F606) with T565's table removal.
Run-together rate f .08.

Varied:

- **n**, tables on the desk: 4, 5.
- **q**, chart strictness in B: .70, .80, .90, 1.0. A's q is 5/7 of B's: .500, .571, .643, .714.

The issue writes "A's q at 5/7 of B's as in T535 (.50 to .70)". This plan reads ".50 to .70" as T535's pair, A .50
and B .70, not as the range of A's q over the grid.

q is a shared dictionary in the imported code (`t489_fusion.Q`). The new script sets it for each text.

As in T565, the chart is not rewritten below six tables. A chart call for an absent table draws a card. So a chart
followed at q does not steer every word at n 4 or 5.

### The reader at q 1.0 (this plan's choice)

The imported reader weighs a table as `q * (chart names it) + (1 - q) * card share`. At q 1.0 that is zero for every
table the chart did not name, and the reader takes its logarithm. The scribe still draws such tables: after 20 refused
bigram draws, and in the card habit. This was found by reading the code, before any value was computed.

The reader therefore reads with `min(q, .999)`. The scribe writes with q. Cells below q 1.0 are unchanged.

## Data

- Layout and manuscript values: `voynich_20261028/data/ZL3b-n.txt` in REPO, which T535's code loads. It is
  byte-identical to `dl/ivtff/ZL3b-n.txt` (sha256 `bf5b6d4a...`).
- Plaintext: Latin Bible `vx.bible`, the first 60,000 words; 56,000 letters used.
- Units: the words of each section's page, paragraph and line layout. B text has as many words as Voynich B, and the
  same for A.

## Seeds

| Use | Seeds | Section | Cells |
|---|---|---|---|
| Positive control | 700 | B | n 6, q .70 |
| Lever and set-order controls | 690, 700 | B | n 4, n 6 (below) |
| Fit | 690-692 | B | all 8 |
| Held out | 700-704 | B and A | the chosen cell and T535 (n 6, q .70) |

B seed 700 at T535's cell is generated in the controls, before the chosen cell is named. Its values are T1834's
committed ones. No other text on seeds 700 to 704 is generated before the chosen cell is committed.

## Statistics

Scored as T1834 scores them (`t1834_scribe.score_text`):

- The 12 traits of T448 and the misses against T535's bands (`scorecard.match`): within 25% of the Voynich value, or
  the trait's floor if wider. Drift matches on yes or no.
- Word types per 10,000 words.
- Singletons: share of word types seen once (`gates.py`).
- Split share: share of one-off words that split into two words each seen five times or more, over the whole section.
- h2: character conditional entropy (`gates.py`, `h2c`).
- Edge coupling, R, word-pair MI, near-repeats.
- Reader: share of letters the fixed key reads back.

**Edge coupling.** Two measures carry that name. The T448 trait is 0.225 in Voynich B. The `gates.py` edge excess is
0.250. The issue sets ".127 against .225", but .127 is T1834's `gates.py` value at 4 tables. The T448 value there is
about .10. Every rule below uses the T448 trait. The `gates.py` value is reported beside it.

## Controls

Run first. A failure of 1 or 2 is control-failed: nothing is fitted or scored.

1. **Positive.** B seed 700 at n 6, f .08, q .70. Every value in `results/t1834/heldout.json`
   `texts.B_n6_f08_seed700` equal, the line and layout hashes among them, and the Voynich B values equal. Current code.
2. **Negative.** A text read with a wrong key: within each quire and role, spellings dealt at random over the codes
   (seed 1834). The reader must recover under 50% of the letters. Run on the control 1 text and on B seed 690 at
   n 4, q 1.0, where the reader is changed.
3. **The lever reaches the scribe.** B seed 690 at n 6: the text at q 1.0 differs from the text at q .70. A failure is
   a harness bug: stop and report.
4. **Set order.** The control 1 text and B seed 690 at n 4, q 1.0, generated and scored under `PYTHONHASHSEED` 0 to 4.
   If the values and the Voynich B values are equal under all five, no value depends on set order. Otherwise every
   cell is reported with the spread over hash seeds 0 to 4.

## Choice rule (fit seeds, B only)

Per cell, medians over seeds 690 to 692.

- **Eligible**: every fit text exists, reads at 99% or more, holds no spelling shared by two letters and changes no
  word edge in revision. These are T535's table controls. The issue names no eligibility rule; this is this plan's
  choice, as in T1834.
- **Pick**, among eligible cells: fewest median misses on the 12 traits.
- **Tie**: smallest summed distance outside band of word types, split share and edge coupling, on the cell medians.
  - Types band: `max(.25 V, 300)` around the Voynich value V.
  - Split band: `.25 V`. Split share is not a T448 trait; 25% is the width T1834 used.
  - Edge band: `max(.25 V, .02)`.
  - Distance: `max(0, |x - V| - band) / V`, summed over the three.
- **Second tie** (this plan's choice): smallest summed `|x - V| / V` of the three.
- **Third tie** (this plan's choice): larger n, then smaller q.

If the eligibility filter changes the pick, the README reports both. T535's cell is shown in the fit tables from
T1834's committed fit values (`results/t1834/fit.json`). It takes no part in the choice.

The chosen cell is named at the end of this file and committed with the fit grid.

## Held out

Seeds 700 to 704, B and A, chosen cell and T535. Medians of five; the reader is the lowest. A takes no part in the
fit.

T1834 chose T535's own cell, so "T535" and "T1834's chosen cell" are one column. T535's texts are generated again and
must equal T1834's committed values. A difference stops the run.

## The hypothesis (this plan's reading)

The issue asks whether a stricter chart restores coupling while types and split share stay in band, "without losing
another trait". There is no verdict label. The README states whether this condition is met, on the chosen cell's
held-out B medians:

1. Word types in band: at most 2,884 per 10k.
2. Split share in band: at least 30.9%.
3. Edge coupling in band: at least .169.
4. No T448 trait lost: no trait whose median matches at T535's cell and misses at the chosen cell. A trait's median
   matches when three or more of the five seeds match it.

A is reported and does not enter.

## Abstain

- No eligible cell: no choice and no held-out run. The grid is reported.
- A held-out text under 99% reader, or with a shared spelling or changed edge: its numbers are reported and marked. The
  chosen cell does not change.
- A held-out text of the chosen cell cannot be written: the condition is not judged.

## Repeat

The whole run is done twice. Result files and text hashes must be byte-identical.

## Chosen cell

**n 4, q 1.0** (A at .714). It has the fewest median misses on the fit seeds, 1 (word-pair MI), so no tie-break is used.
The eligibility filter removes no cell. Numbers: [fit.json](fit.json).
