# T902 plan

Committed before any cross, skip or line-edge pair is scored. The rule is issue #505's. These are
the choices it leaves open.

## Text

- Loci of type P in `ZL3b-n.txt` and `IT2a-n.txt`, on pages with `$L` A or B.
- Words split at `.`, `,`, `<->` and `<~>`. `[a:b]` takes `a`. Ligature braces are removed. A rare
  glyph code is one unit. An unreadable `?` is a unit like any other.
- A paragraph runs from a `<%>` line to a `<$>` line on one page. A line outside any open paragraph
  starts a new one. The `<%>` line gives no pair.
- Lines of one word give no pair and are not a target. A two-word line's one pair is in both
  line-edge arms. The line between the two lines of a skip pair may have any length.
- Core: the EVA units without the first and last, joined by `.`. A word of one or two units has the
  empty core.
- Near-copies: whole words within one unit edit.

## Score

- Mid-line pairs: two neighboring words of a line, neither its first nor its last word. A pair across
  a drawing gap counts.
- V in `P(b) = (n_b+.5)/(N+.5V)` is the number of distinct target cores in the language's mid-line
  pairs, over all pages.
- Each page with two or more pairs in an arm gives the observed sum minus its exchange mean, and the
  exchange variance `sum(C^2)/(k-1)` of the double-centred k by k score matrix. A page with one pair
  is left out of the arm and of its denominator.
- `R = sum(excess) / sum(pairs x mid-line excess per pair of the page's language)`. `se` and `z` use
  the summed variance.

## Gate

- A plant arm takes, on each page, as many mid-line pairs as the arm has pairs there, without
  replacement, and at most all of the page's mid-line pairs. Arms are drawn independently.
- Counting an arm's pairs reads its words only to drop near-copies. No score is computed.
- linked: the drawn pairs as they are. exchanged: each source with the target of a mid-line pair
  drawn at random from the page.
- altered: each linked target is replaced, with probability .4 or .6, by the core of a line's first
  word drawn from the language (paragraph first lines and one-word lines out).
- Bars, in each reading, of 500 trials: carried supported >= 450; reset refuted >= 350 and supported
  <= 10; near supported <= 50. `supported` and `refuted` are the rule's conditions on that reading's
  plant.

## Verdict

As filed. `explained-by-control` when both readings have R >= .3 and z >= 2.576 but not both have
`D >= 1.96 se_D`.

## Beside, no verdict

- A and B apart.
- Pairs across a drawing gap on lines after a paragraph's first.
- All arms and the model with near-copies kept.

## Order

1. Commit this plan and `scripts/t902_corebreak.py`.
2. Run `gate`, commit and push `gate.csv`.
3. Run `run`, which refuses a verdict unless the gate's bars pass.
