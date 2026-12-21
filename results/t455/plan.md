# T455 plan: composing at the pen from a written table of word parts

Fixed before any scoring. Only the part inventory's sizes (distinct parts per column) were looked at.

## Hypothesis

On the desk lies a sheet with three columns: prefixes, cores and suffixes. For each word the scribe reads one entry from
each column, left to right. He keeps a finger on each column. With probability s it stays on the row used last; otherwise
it moves by a fixed rule. No source text. If this is how the Voynich was made, its near-copies of neighboring words come
from fingers that have not moved, or moved only a little.

The alternative to beat is Timm and Schinner's self-citation (copy an earlier word on the page and modify it).

## Table, built from one section's words (ZL paragraph text, `scorecard.structure`)

- Parts: the core is the first unbroken run of gallows and bench units (k t p f ckh cth cph cfh ch sh e). The prefix is
  what stands before it, the suffix what follows. A word without such units is all suffix. Every word parses.
- Row length: each column has 200 rows. Parts get rows in proportion to their token counts (largest remainder), so a
  common part is written on several rows and a rare one is left off the sheet. An empty part is an entry like any other.
- Row order: parts sorted by their glyph sequence, the copies of a part on consecutive rows. Parts with the same start
  stand next to each other.

Building the table from Voynich words hands the generator the inventory of Voynich word parts and their frequencies. This
is fair to compare with Timm's generator, which also starts from Voynich-like words, but it is an advantage that a real
source text would not get.

## Move rule and grid (12 settings)

s in {0.2, 0.4, 0.6, 0.8} times three move rules, applied to each column on its own when the finger does not stay:

- `step`: to the row above or below;
- `slide`: 1 to 10 rows up or down, uniform;
- `jump`: any row, uniform.

The column wraps at its ends. The three fingers start on random rows and are never reset. If all three entries are empty,
he moves the fingers again before writing.

## Lines

The word stream is poured into the section's paragraph layout with `scorecard.wrap_into`, scaled by the generated mean
word length over the Voynich's, as in T448.

## Scoring and choice

T448's 12-trait harness (`t448_abbreviated_latin.measures`, seed 448, targets from the Voynich section).
Each setting is generated with 5 seeds (455-459). Its score is the median number of missed traits.
The setting is chosen on A only (table from A's words, A layout): lowest median misses; ties go to the lowest mean over seeds
of the misses, then to the lowest mean distance |value - target| / band over the 11 numeric traits.
Then B's table is built from B's words the same way and scored on B with the chosen setting, no further tuning.

## Controls (run and reported first)

1. Harness: the Timm text rescored here misses 7 traits in layout A and 4 in B, as in T448. If not, control-failed.
2. Legality: every word written by any run splits into a prefix, core and suffix that are on the sheet. If not,
   control-failed.
3. s = 0 with `jump` (a random row each time) on A and B must miss the near-repeat trait. If it matches, the table alone
   makes near-copies; that is reported.
   Near-repeat excess is measured against a within-page shuffle, so independent rows are expected to give about zero.

## Decision rule (from the issue)

On B, held out, median misses of the chosen setting:

- favored if at most 3 (Timm in B misses 4);
- refuted if 8 or more (heavy-abbreviated Latin Bible in B misses 7);
- otherwise undecided.

Abstain (control-failed) if control 1 or 2 fails.

## Descriptive only

`gates.py` edge MI, edge excess, singleton share and h2 for the chosen setting against the Voynich section cut to the
same token count. These do not change the verdict.
