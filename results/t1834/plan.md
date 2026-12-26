# T1834 plan: fewer tables and more joined words

Issue #1442. Written and committed before any T1834 value was computed.

This is a build task with no verdict. It generates our own cipher text and decodes nothing in the manuscript.

This is not a blind design. The levers were picked after T535, T539, T550 and T565 showed their effects one at a time.

## Settings

T535's scribe (F606), imported unchanged: chart r2, m .25, fixed card order, deck exponent 2, edge-keeping strict quire
revisions r .05, card habit h .4, q .70 in B and .50 in A.

Varied:

- **n**, tables on the desk: 4, 5, 6.
- **f**, run-together rate: .04, .08, .12, .16.

For n < 6 the table removal is T565's (`scripts/t565_fewer_tables.py`, imported):

- The least carded tables go, ties by the deck's fixed order, last first. n 5 puts away gamma2. n 4 puts away gamma1
  and gamma2.
- The 52 cards are dealt again over the n tables by the same rule.
- The chart is not rewritten. A chart call for an absent table draws a card.
- Revisions and the ambiguity check cover only the tables on the desk. Legal glyph pairs stay those of all six.
- The reader is told which tables are in use.

## Data

- Layout and manuscript values: `voynich_20261028/data/ZL3b-n.txt` in REPO, which T535's code loads. It is
  byte-identical to `dl/ivtff/ZL3b-n.txt` (sha256 `bf5b6d4a...`).
- Plaintext: Latin Bible `vx.bible`, the first 60,000 words; 56,000 letters used.
- Units: the words of each section's page, paragraph and line layout. B text has as many words as Voynich B, and the
  same for A.

## Seeds

| Use | Seeds | Section | Cells |
|---|---|---|---|
| Positive control | 610 | B | n 6, f .08 |
| Fit | 690-692 | B | all 12 |
| Held out | 700-704 | B and A | the chosen cell and T535 (n 6, f .08) |

## Statistics

Scored as T535 scores them (`E.write` then `E.score`):

- The 12 traits of T448 and the misses against T535's bands (`SC.match`).
- Word types per 10,000 words.
- Singletons: share of word types seen once (`gates.py`).
- Split share: share of one-off words that split into two words each seen five times or more, over the whole section
  (T592's full section size).
- h2: character conditional entropy (`gates.py`, `h2c`).
- Edge coupling (`gates.py` edge excess), R, word-pair MI.
- Reader: share of letters the fixed key reads back.

## Controls

Run first, in this order. A failure of 1 or 2 is control-failed: nothing is fitted or scored.

1. **Positive.** B seed 610 at n 6, f .08 reproduces T535's committed values. `results/t535/B_seed610` lines and layout
   byte for byte. Every field of `t535.json` `full|B|610` equal. The Voynich B values equal `t535.json`'s.
2. **Negative.** The same text read with a wrong key: within each quire and role, spellings dealt at random over the
   codes (seed 1834). The reader must recover under 50% of the letters.
3. **Set order.** The same text generated under `PYTHONHASHSEED` 1 to 4. Byte-identical means no value depends on set
   order. If it differs, every cell is reported with the spread over hash seeds 0 to 4.

## Choice rule (fit seeds, B only)

Per cell, medians over seeds 690 to 692.

- **Eligible**: every fit text exists, reads at 99% or more, holds no spelling shared by two letters and changes no
  word edge in revision. These are T535's table controls. The issue names no eligibility rule; this is this plan's
  choice.
- **Pick**, among eligible cells: fewest median misses on the 12 traits.
- **First tie**: smallest summed distance outside band of word types and split share, on the cell medians.
  - Types band: T535's, `max(.25 V, 300)` around the Voynich value V.
  - Split band: `.25 V`. Split share is not a T448 trait; 25% is the width T550 and T565 used.
  - Distance: `max(0, |x - V| - band) / V`, summed over the two.
- **Second tie** (this plan's choice): smallest summed `|x - V| / V` of types and split share.
- **Third tie** (this plan's choice): larger n, then smaller f.

If the eligibility filter changes the pick, the README reports both.

The chosen cell is named at the end of this file and committed before any seed from 700 to 704 is generated.

## Held out

Seeds 700 to 704, B and A, chosen cell and T535. Medians of five. A takes no part in the fit. T535's committed medians
on seeds 610 to 614 are shown beside them for reference.

## Abstain

- No eligible cell: no choice and no held-out run. The grid is reported.
- A held-out text under 99% reader, or with a shared spelling or changed edge: its numbers are reported and marked. The
  chosen cell does not change.

## Repeat

The whole run is done twice. Result files and text hashes must be byte-identical.
