# T1833 plan: a cipher scribe who changes tables at each line

Issue #1441. Written before any value it judges. A build task: no verdict on the manuscript. It writes our own
cipher text only and decodes nothing. README.md reports each arm beside T535's baseline.

## Scribe

T535's combined scribe (`scripts/t535_combined_edge.py`, imported) with every F606 setting unchanged: h .4, r .05
(strict, edge-keeping quire revisions), f .08, q .70 (B) / .50 (A), deck s 2, modification rate .25. Plaintext: Latin
Bible, `vx.bible`, the first 60,000 words (56,000 letters used). Layout: T535's page and paragraph skeleton of ZL3b,
languages A and B.

A **table group** is a set of the six Naibbe tables (of the current quire). G groups partition the six tables.

Line cycle:

- A paragraph is one paragraph of the layout skeleton, as T586 cuts it (a paragraph-start marker, or the first line
  on its page).
- The paragraph's first line is written from the first group in the order. Each new line inside the paragraph takes
  the next group, wrapping after G. The next paragraph restarts at the first group.
- A line starts when a word overflows the line width. That word is enciphered again from the new line's group, as
  T535 already enciphers it again.
- On a line, every choice comes from the group: the card (each group keeps its own shuffled deck of its tables'
  cards, at T535's counts), the chart (used only when the table it names is in the group, else a card) and the
  nearest-spelling habit (spellings of the group's tables only). Ambiguous bigram spellings are still checked against
  all six tables. When a group has no unambiguous spelling for a pair of letters, that one word is drawn from all six
  tables, and the count of such words is reported.

**Gallows head (chosen here).** No Naibbe table writes gallows-headed words, so no group is gallows-headed as it
stands. The scribe sets one gallows before the first word of a paragraph's first line, drawn uniformly from k, t, p, f
(`random.Random("head {seed}")`). It carries no letter. The head belongs to the paragraph start only: when the cycle
wraps back to the first group inside a paragraph, no gallows is added. The reader strips it. The other reading, a
group whose every line is gallows-headed, is not built.

**Arm (a).** Groups only spell letters differently. The fixed key is T535's reader unchanged: it holds all six tables
of each quire and knows nothing about lines.

**Arm (b).** Arm (a), and at cycle position k (0 to G-1) the scribe writes letter x with the spelling that carries
the k-th letter after x in the table alphabet `abcdefghilmnopqrstuvxyz` (cyclic). The same G and order as arm (a).

**T535 (baseline).** T535's own code, no cycle and no head.

## Measures

Per text:

- **12 traits** of T448's scorecard, as T535 scores them (`t535.measure`), misses counted by `t448.misses` against
  the same manuscript values and bands.
- **T549's four** (`t549.four`): echo peak, same-opening O/E, opening MI z (both inside paragraphs, T327's null) and
  its `word` value. The issue calls the fourth "repeat-from-above O/E". T549's code computes the same word twice in a
  row (F656, as corrected), and that is what is reported. Echo at distance 0 is shown beside it, since it is the value
  about the word above.
- **T586** (`scripts/t586_openings.py`): pairs are consecutive lines on one page, paragraph starts included. Directed
  pairs o>q, q>ch, q>sh, d>q: O, E and O/E for all four in both languages. Gallows after gallows O/E, gallows being
  `k t p f ckh cth cph cfh`. Opening MI and its z for all pairs and for line 1 to line 2 (above is a paragraph's first
  line, below is not).
- **Letters read back** by the fixed key (`t512.recover`'s scoring, with the gallows head stripped). Arm (b) also
  with a line-state reader that knows each line's k.
- Words drawn from all six tables because the group had none.

**T586 without numpy.** `t586_openings.py` imports numpy, and this task allows the standard library only. Its
gallows set and `t325.build` are imported, with an empty stand-in for numpy. Counts are redone in plain Python. The
expected count E under its null (lines shuffled within the page) has a closed form and is computed exactly instead of
from 2,000 draws: a page of n lines adds 1/n of its count over all ordered pairs of distinct lines. MI z has no closed
form: 2,000 within-page shuffles, `random.Random(586)`.

## Choosing G and the order (fit, B only, seeds 690 to 692)

Candidates: every partition of the six tables into G = 3, 4 or 6 groups, in every order (540 + 1,560 + 720 = 2,820
scribes), arm (a).

Distance D of a text = the sum over q>ch, q>sh, d>q and gallows-after-gallows of |ln(model O/E / manuscript O/E)|,
with model O/E taken as (O + .5)/(E + .5). Manuscript B values are those this code computes for control 3.

1. Screen: D at seed 690 for all candidates. Ties break by G, then by the group order as text.
2. Finalists: the four lowest D of each G (12). Each is scored on seeds 690, 691 and 692: D and the 12-trait misses.
3. Choice: among finalists whose median B misses are at most 2 (T549's B bar), the lowest mean D. If none is, the
   fewest total misses, then the lowest mean D.

The choice is written below this line and pushed before any seed from 700 to 704 is generated. The directed pairs
and gallows O/E are fitted in B. The held-out seeds only redraw the scribe's chances on the same text and layout.
A's values are not fitted.

**Choice:** G = 3, order `beta3+gamma2|beta1+gamma1|alpha+beta2`. No finalist has median B misses of at most 2. This
one has the fewest total misses over seeds 690 to 692 (13, against 16 for the next), at mean D 2.46 (`fit.md`).

## Held-out run

Arms T535, (a), (b); languages B and A; seeds 700 to 704: 30 texts. Each table shows the median and range over seeds.

## Controls, run first, output kept even if failed

A failed control 1 or 2 stops the run as control-failed: no arm is scored.

| # | Control | Pass bar |
|---|---|---|
| 1 | Positive: the harness at seed 610, B and A | as amended (1 below): lines and layout byte-identical to T535's saved files; every value T535 committed for the run (`t535.json`) equal under the old page-distance sum; under current code only drift's rho differs |
| 2 | Cycle code switched on with one group of all six tables and no head, seed 610, B and A | lines and layout byte-identical to T535's saved files |
| 3 | Instrument: the T586 code here on the manuscript | observed counts of the directed pairs equal T586's (A q>ch 32, o>q 79; B q>ch 32, q>sh 33, d>q 84); each E within 4 Monte Carlo standard errors of T586's 2,000-draw mean; gallows-after-gallows O/E .30 (A) and .55 (B) at two decimals |
| 4 | Negative: T535 seed 610 text with line order shuffled within each page, 200 shuffles (seeds `neg 0` to `neg 199`), B and A | mean O/E of each directed pair with E of at least 2 in [.9, 1.1]; mean absolute opening MI z (all pairs) at most 2 |

Controls on the arms, checked as they run:

| # | Control | Pass bar |
|---|---|---|
| 5 | Arm (b), line-state reader (the cipher stays readable with a line state) | at least 99% of letters in every held-out text |
| 6 | Arm (b), fixed key on lines with k > 0 (the shift is real) | under 50% of letters in every held-out text |
| 7 | T535 baseline at seeds 700 to 704 | recovered, misses and T549's four equal T549's committed `base` values |

A failed control 5 or 6 voids arm (b). A failed control 7 voids the baseline column. Arm (a)'s fixed-key share is a
result, not a control.

## Abstain

A text that cannot be written (plaintext used up) is reported as undecodable and left out of its median. An arm with
fewer than 3 of 5 writable seeds in a language is not summarized there.

## Runs

`PYTHONHASHSEED=0 nice -n 10 python3.14 -P -s -B scripts/t1833_scribe.py REPO BIBLES WORK DL OUTDIR SLOTDL STAGE`,
2 processes. SLOTDL is DL. The held-out stage runs twice, at PYTHONHASHSEED 0 and then 1 (amendment 3), and its
outputs must be byte-identical. A probe before this plan found T535's text at seed 610 unchanged at PYTHONHASHSEED 1
and 2.

Inputs (SHA-256): ZL3b-n.txt `bf5b6d4ac1e3a51b`, Latin.xml `5bba9f75c06858a2`, naibbe_tables.csv `434683bbae338737`.
The chain reads ZL3b-n from REPO; it is byte-identical to the copy in `dl/ivtff`.

## Output

`results/t1833/`: `plan.md`, `controls_first.md`, `controls_first.json`, `controls.md`, `controls.json`, `fit.json`, `fit.md`, `t1833.json`, `t1833.md`,
`README.md`, `t1833.svg`, and the held-out texts of arms (a) and (b).
Scripts: `scripts/t1833_scribe.py`, `scripts/t1833_graph.py`.

## Amendments, committed before any arm is scored

1. **Control 1 failed as written** (`controls_first.md`). Both texts matched T535 byte for byte and 15 of 16 committed
   values were equal. The sixteenth, the trait block, differed in drift's rho alone: .062269 against .062235 committed
   (B), .175347 against .175287 (A). `7977b73d` made the page-distance sum in `t156_161.js` run in sorted order after
   T535 committed its values. With the old sum put back, every value is equal. The coordinator set the amended bar
   above. All scoring uses current code, T535's baseline included.
2. **Pairs the deck never deals.** The s = 2 deck holds 44 alpha cards, 4 beta1 and one each of the other four. A group
   of small tables has a deck of a few cards, dealt in turn, so it can go 10,000 tries without dealing a pair that it
   can spell. One of the group's unambiguous spellings is then drawn uniformly, and the word is counted. Words with no
   spelling in the group still go to all six tables, as above.
3. **Set order.** The second held-out run uses PYTHONHASHSEED=1.

Before these amendments, smoke tests of the code at fit seed 690 printed read-back shares and opening O/E for three
arbitrary groupings. No order or bar was taken from them.
