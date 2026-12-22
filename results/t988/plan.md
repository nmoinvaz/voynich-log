# T988 plan

The rule is the one filed on issue #591. This file fixes what the rule leaves open. It is written
before the gate runs and before the manuscript's line order is scored.

## Verdict

* A reading is supported if `p <= .01`. It is refuted if `p > .01` and `R` is below the 5th
  percentile (linear interpolation) of the 200 planted copies' `R`. Else it is undecided.
* The task takes the verdict both readings share, else undecided.
* control-failed if any bar fails in either reading: plant, no plant, Dioscorides or the
  natural-text check. The manuscript is then not scored.

## Reading

* Inputs: `dl/ivtff/ZL3b-n.txt` and `IT2a-n.txt`, read by T979's `load()` and `clean()`: loci of
  any P type on pages with `$L=A` or `$L=B`, lines with no words left out.
* A paragraph opens at a line with `<%>` and closes at a line with `<$>` on the same page.
* `n` counts the kept lines. A line of one or two words holds no word after the edge drop but keeps
  its place. A paragraph needs 2 kept lines.
* Tokens and paragraphs for the unit thresholds are counted over kept words.
* A unit whose paragraph sums are all zero has no `z` and is left out.
* `p = (1 + draws with R* >= R - 1e-9) / 10,001`.
* Each copy, draw and text has its own numpy generator, seeded with 64 bits from
  `Random(f'988:{label}')`.

## Gate

* The manuscript's kept lines are shuffled within paragraphs before anything is summed.
* Plant: `round(.15 U)` units chosen at random. Each of their tokens, with probability .3, trades
  places with a word of an unchosen type drawn from all later lines of its paragraph. A token with
  no such word stays.
* Dioscorides: `div` chapters other than the preface, `note`, `bibl` and `head` removed, lowercased
  runs of letters. Chapters are taken in random order and cut into lines, with word counts drawn
  from the reading's lines other than paragraph first and last. A chapter needs 4 lines. The same
  drops apply. Chapters are added until the kept words reach the reading's. All share one
  "language".

## Controls

* Natural text: `<seg>` content of the four Bibles. Each draw takes a running stretch from a random
  start and pours it into the reading's paragraph shapes, with their A and B labels.
* Timm: each of the 20 texts is poured from its start. The texts hold 26,072 to 28,506 words and
  the shapes 28,821 (ZL3b), so paragraphs a text cannot fill are left out.

## If supported

* Lines 3 to n-1 are scored the same way. If `p > .01` there, the finding says second line only.
* The ten units with the largest `z` are listed as description.
