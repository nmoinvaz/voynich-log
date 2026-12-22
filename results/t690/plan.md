# T690 plan: are items 2 and 7 (the junction, word as one unit) shared by every hand?

Written before any observed per-hand value. The gate phase plants into each hand's shuffled text and never computes item 2 or 7 on a hand's real text. `score` runs after this file and the gate files are hashed in `order.txt`. Nothing is committed from this sprite; the coordinator commits.

## Question

Item 2 (the previous word's last glyph biases the next word's first glyph) and item 7 (each word acts as one unit) were measured on whole Currier A and B. Coupling differs between A and B. If the junction is a habit of each scribe, it may differ between the B hands (2, 3, 5). If it belongs to the system, every hand with enough text shows it.

Favors "shared": every testable hand positive on the item's own threshold. Favors "a habit of one hand": exactly one testable hand positive and the others not. Refutes "shared": a testable hand with a negative result. The evidence cannot answer if fewer than two hands pass the gate; then the verdict is untestable.

## Rule as run

- Readings: ZL3b-n primary (ZL decides), IT2a-n beside. Loaders: `t130_133.zl_lines` and `anomaly_map.headers` for ZL, `t414_load.lines_any` and `headers_any` for IT2a (the same formats from the IT2a file).
- Hand: the page's `$H` header. Pages without `$H` (f115r) are left out, as in T668. Hand 4 and one hand 3 page carry no `$L`; the item loaders build only Currier A or B text, so they give no paragraph lines. Hand 4 is therefore not testable for either item and is reported as having no lines.
- Cells. A hand's text is its pages in its own language, since both items have per-language thresholds and seeds:

| Cell | Pages | Language | Paragraphs / lines / words, ZL3b | Paragraphs / lines / words, IT2a |
|---|---|---|---|---|
| 1 | hand 1 | A | 227 / 1,477 / 10,447 | 244 / 1,477 / 10,349 |
| 2 | hand 2 | B | 164 / 1,227 / 10,773 | 174 / 1,228 / 10,704 |
| 3 | hand 3 | B | 285 / 1,100 / 10,893 | 290 / 1,099 / 10,775 |
| 5 | hand 5 | B | 16 / 94 / 871 | 16 / 94 / 874 |
| A-1 | A pages of a hand other than 1 (two hand 3 pages) | A | 7 / 80 / 747 | 9 / 80 / 732 |

  Hand 3's two A pages sit in cell A-1, not in cell 3. T668 pooled them in hand 3; this task cannot, because the thresholds differ by language. Beside, not deciding: hand 1 against cell A-1.
- Statistic and threshold, each item's core function unchanged, per cell:
  - Item 2: `t325_oddity_screen.screen` with T327's pairings, first pairing "word i -> word i+1", features L -> F; seed 7 (A) or 1007 (B) plus 13; 200 permutations inside the line and place class (T389 `item2`). Positive = MI z >= 4 and same-glyph z <= -4 (`T.ZCUT`).
  - Item 7: `t367_word_profile.profile` on `t362_square.layout_units` of the cell, `Random(367)`; ratios R end-start, end-end, start-start against T367's natural ranges widened 1.5 each way, per `t389_panel.R367`. Positive = "word-like" (all three in).
- Reproduction first (`repro.json`): the pooled ZL values of both items through this code must equal T389's logged values (item 2 A: MI z 33.30, same z -6.79, O/E .734; B: 102.24, -6.76, .800; item 7 A .185/.088/.114, B .180/.064/.090) and the item 7 IT2a values T414 logged (A .17/.09/.11, B .18/.06/.11). The cell code must also equal `t389_panel.item2` and `item7` on the pooled text. Any mismatch stops the task.

## Plants and gate

**Item 2.** Its original task is T327 (F325, which re-ran T325 with line-level nulls). T327's positive controls plant (a) rhyme, 25% of words take the previous word's last glyph, and (b) right-margin avoidance, a line's last glyph replaced at 60% when it equals the line above's. Both rewrite one glyph of a word with a stated probability. Neither plants the junction slot (L -> F) that item 2 measures, so the plant moves T327's mechanism there. Two versions, both run:

- Plant 1, junction table (decides the gate): each word after the first in a line has its first glyph redrawn with probability 1/2 from the pooled ZL frequency of first glyph given the previous word's last glyph (pooled over the cell's language, same reading). Half the probability of the pooled junction, so half the pooled same-glyph deficit to first order.
- Plant 2, T327's avoidance moved to the junction: when a word's first glyph equals the previous word's last glyph, it is replaced at q = half the pooled ZL same-glyph deficit (q = .5 x (1 - pooled O/E)) by another first glyph drawn from the pooled first-glyph mix. Reported beside.

The base for planting is the cell's text with the structure removed: `t325_oddity_screen.negative` (words permuted among slots of the same paragraph, place in line and line class), T327's own negative. T327's in-line null cannot be the base, since it leaves first and last positions in place. 20 fresh bases per cell, 20 unplanted bases for false positives (the same bases). A cell is testable for item 2 when plant 1 is found positive on the item's own threshold (MI z >= 4 and same z <= -4) in at least 16 of 20.

Chosen after one smoke on hand 5's shuffled text, before any real value: the plant at half strength gives MI z about 4-5 but same z only about -1 in a small hand. Half the pooled same-glyph z is already about -3.4 in the whole of A or B (pooled -6.8), so the conjunction at the item's own threshold may leave every cell untestable. The primary rule stays the item's own conjunction. Beside, exploratory, each with its own gate (plant 1 found in at least 16 of 20 on that half alone): an MI-only call (MI z >= 4) and a same-glyph-only call (same z <= -4).

**Item 7.** No plant in its history. T362's controls are Bible text coded with B's own parts (solver controls), T367's are Latin, Italian and German poured into the lines (natural-range comparators), T368/T369 use T331's generator as a comparator, and T414 and T389 reran unplanted. None writes a word-unit effect into a text. Item 7 is reported per hand as descriptive only, with no verdict. Beside it: 20 random draws of whole pages from the same language, each as many words as the cell, with the same profile, giving the spread of R by size (exploratory; hand 1 is nearly all of A, so its draws overlap it).

## Verdict (item 2, ZL3b decides)

Per item: shared if every testable hand (at least two) is positive; one hand's if exactly one testable hand is positive and the others are not; untestable if fewer than two hands pass the gate; else mixed. Cells 1, 2, 3 and 5 decide. A-1 is beside. Item 7: no verdict, descriptive.

Beside: IT2a for both items; hand 1 against A-1 where each is testable.

## Run

`t690_hands.py` modes `repro`, `gate`, `score`, `report`; `t690_graph.py` draws `t690.svg`. At most 4 processes under `nice -n 10`, each run under 20 minutes. The `order.txt` file records sha256 of this file, the script and the gate files before `score`.
