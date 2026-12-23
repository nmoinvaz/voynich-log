# T1602 plan: Zattera's four sequences within one hand

Issue #1205. The rule in the issue is fixed. This file fills the steps it leaves open. It was
written from page headers and word counts only (`survey.txt`). No feature value had been computed.

## Text

* File: `dl/ivtff/ZL3b-n.txt`, sha256 `bf5b6d4a...`.
* Page fields: section `$I`, language `$L`, hand `$H`, quire `$Q`. `$I`, `$H` and `$Q` are on all
  227 pages. `$L` is missing on 30 pages, none of which enters a language or section set.
* Loci: all of them (paragraph, label, circle, radius).
* Cleaning: comments and `<...>` tags removed; `<->` and `<~>` break words; `[a:b]` reads `a`;
  braces and apostrophes removed, their letters kept.
* Words: split on `.`, `,` and space. A page needs at least 100 words.
* Glyphs: `cth ckh cph cfh ch sh` are one glyph each, as are `@nnn;` and `?`. Every other letter
  is one glyph. Glyph pairs are adjacent glyphs inside a word.

## Features

Four numbers per page, each per 1,000 glyph pairs of that page:

| Feature | Count |
|---|---|
| ed | pairs `e` `d` |
| eo | pairs `e` `o` |
| cth | words whose first glyph is `cth` |
| so | pairs `s` `o` |

Choices the rule leaves open:

* One denominator for all four. The other reading gives `cth` as a share of words. It is not run.
* `ee` is two letters, so `eed` holds one `ed`. Zattera's Slot alphabet writes `ee` as one
  character, and Figure 6 of the paper mixes EVA and Slot spellings. The Slot reading is not run.
* `so` is the pair anywhere in a word, as in Figure 6. `sho` does not count.

## Classifier

Nearest centroid, Euclidean, leave-one-quire-out. Each feature is standardized with the mean and
population sd of the training pages of that fold. A feature with sd 0 counts as 0. A class with no
training page in a fold cannot be predicted there. Ties go to the first class in sorted order.
Balanced accuracy is the mean of the per-class recalls over all held-out predictions.

## Page sets

Counts are pages with at least 100 words. Quire letters are `$Q`, with pages per quire.

| Set | Header rule | Pages | Quires |
|---|---|---:|---|
| Hand 1 Herbal A | I=H, L=A, H=1 | 19 | A5 C5 F3 G4 O1 Q1 |
| Hand 1 Pharmaceutical | I=P, H=1 | 15 | O6 S9 |
| Hand 2 Herbal B | I=H, L=B, H=2 | 16 | D2 E7 F4 G3 |
| Hand 2 Biological | I=B, H=2 | 19 | M19 |

The page names are in `survey.txt` under `all loci`.

* Positive control: every page with `$L` A or B, any section and hand.
* Five sections, all hands: Herbal A (I=H, L=A), Herbal B (I=H, L=B), Recipes (I=S, which includes
  f58r and f58v in language A), Biological (I=B), Pharmaceutical (I=P).

## Abstain

The rule says: "Undecided for a contrast with fewer than 8 pages in either section or fewer than
3 quires." I read "3 quires" as applying to each section. On that reading:

* Hand 1 is **undecided**: Pharmaceutical has 2 quires.
* Hand 2 is **undecided**: Biological has 1 quire.

So the overall verdict is **undecided**, known from the headers alone.

The other reading counts the quires of the whole contrast (7 for hand 1, 5 for hand 2). Hand 2
still cannot be scored there: with quire M held out there is no Biological page to build a centroid
from. So hand 2 is undecided and the overall verdict is undecided on both readings.

## What is still computed

In this order:

1. Positive control: balanced accuracy, bar at least 85%. If it fails, the verdict is
   control-failed and nothing below is run.
2. Hand 1, **non-deciding**, for the other reading: balanced accuracy and its p against 1,000
   shuffles of the two section labels among the 34 pages, `random.Random(1602)`,
   p = (1 + shuffles at or above the observed value) / 1001. The bars are printed beside it
   (p below .01 and at least 70%) but they change no verdict.
3. Five sections, all hands, non-deciding: accuracy and balanced accuracy beside Zattera's 92%.
   With one quire, Biological recall is 0 by construction, so the highest reachable accuracy is
   printed too.
4. Hand 2 is not scored.

The shuffles ignore quires, while the real Pharmaceutical label covers only two of them. The p is
therefore likely too small, and the README says so if it is used.

## Checks

Two runs, byte-identical. No result depends on set order; the runs use `PYTHONHASHSEED` 0 to 4.
Python 3.14 standard library, one process at `nice -n 10`.
