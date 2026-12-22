# T518 plan: slot-regular share as a descriptive column

Written before any model text was scored. The Voynich ZL3b shares were already known from T463.

## Question

Do the current models write words that fit Zattera's 12-slot grammar as often as the Voynich does?
In the scribe's terms: whatever he has on the desk (tables, sheets, cards, a text to copy), does the
word he writes next keep the sign order the manuscript keeps?

## Measure

`scripts/t463_slots.py` classifier and EVA to Slot converter, unchanged. Words are glyph tuples of EVA
strings, joined and converted. Each token is regular, separable or unseparable. Shares are over
readable tokens and readable types, per Currier section (A, B).

The Voynich of a section is the paragraph text the models were laid out in
(`scorecard.structure`, A 11,194 and B 22,996 tokens). A model text with fewer tokens is compared with
the mean of 20 random subsamples of the Voynich at its count; a longer one is cut to the section's count.

## Texts

T503 `common_r020` (5 seeds per section), T509 (B, 5 seeds), T466 chosen setting (Latin, Italian),
T515 best A cell s 2 f .15 (A, 2 seeds, from commit af0fc1f), Timm as the scorecard pours it, Naibbe
with T461 defaults (q = 0, Latin and Italian) and the archive Naibbe ciphertext.

## Rule (from the issue)

Report only. A model and section whose median regular token share is more than 5 points from the
Voynich, in either direction, is listed as an open lead. No task is filed here.
The issue's hypothesis (slot grammar plus edge coupling beats either alone) needs a new generator and
is not tested.

## Controls, run first

1. The classifier gives Zattera's published counts on his concordance, all eight cells.
2. The converter and classifier give T463's ZL3b shares for A and B (80.1/49.0, 84.7/49.1).
3. Floor: glyph units shuffled inside each concordance token drop the regular token share by at least 30 points.

If any fails: control-failed, nothing is scored.

## Abstaining

A model text with under 95% of tokens readable by the converter gets no gap and no lead.
The column is descriptive and does not enter the T448 trait count.
