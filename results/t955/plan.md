# T955 · Does an independent recount reproduce T937's circular-text endings?

[Issue 558](https://github.com/nmoinvaz/voynich-log/issues/558), branch runs/i558-t955 from origin/main (0a27a852).
Runner surface-laptop-4, Python 3.10 standard library, one process at below-normal priority.
Frozen before any count. Inputs read: the issue body, the rule on #540, results/t937/README.md and
results/t937/plan.md. Two lines of the data files were looked at to see how Cc loci and markup are written
(no count was made). T937's and T442's code and tables are not opened until the recount is written and run.

## Rule (issue body)

Rebuild T442's Cc loci in its numeric folio scope (at least 5 tokens, lowercase a-z after T442's markup
handling; dots, commas, `<->` and `<~>` separate; cth ckh cph cfh ch sh atomic), the count X of loci whose
final word has at most 2 glyphs, and the exact rotation null as the convolution of Bernoulli probabilities
k/n; compare loci, pages, words, X, E, the upper p, the critical X, the exact size and the power at 4 times
the odds. supported if every decisive number reproduces (counts exact, probabilities to 4 decimals); refuted
if a decisive number fails under that reading, with a concrete case; undecided if a check cannot run.

Decisive numbers (T937 README and the #540 table):

| Reading | Loci | Pages | Variable | Words | X | E | Upper p | Cut | Size | Power at 4× |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ZL3b-n | 40 | 23 | 36 | 1050 | 6 | 5.97 | .5669 | 11 | .02470 | .95373 |
| IT2a-n | 49 | 24 | 43 | 1281 | 7 | 6.54 | .4883 | 11 | .04841 | .98487 |

Beside, not decisive: Cc records 72 and 72, under five words 1 and 1, nonplain 31 and 22; first-slot short
count 1 and 1 (both at f57v.2); shared subset (34 loci) short last 4 and 5 with E 5.15 and 4.56, short first
1 and 1; f70r2 holds two of ZL's six short endings and IT's seven fall on separate pages; the margins SHA256;
null and plant calls (5 and 186 ZL, 6 and 197 IT); the 32.8% chance that ZL misses the gate at threefold
odds.

## Method

1. Read ZL3b-n.txt and IT2a-n.txt. A Cc locus is a locus line whose type letter is C and next letter c
   (`<f57v.2,@Cc>`), any mark. Its page must have a numeric folio (`f`, digits, r or v, optional digit);
   fRos is out. Numeric locus is the integer after the dot. Loci with a letter suffix are skipped.
2. Text of the locus: remove `<!...>` comments; take the first alternative of each `[a:b]`; drop `{` and `}`
   keeping their contents; split on `.`, `,`, `<->` and `<~>`; drop empty strings. Other angle tags are left
   in place (so they make a token nonplain).
3. A locus with fewer than 5 tokens is under five. Otherwise it is eligible only if every token fully
   matches `[a-z]+`; any other token makes the whole locus nonplain and drops it.
4. Glyphs by a left-to-right scan: cth, ckh, cph, cfh (one each), then ch and sh, else one letter. Short
   means 1 or 2 glyphs. For a locus: n tokens, k short tokens, last token short or not.
5. X = number of loci whose last token is short. Null: each locus rotates uniformly, so its last token is
   short with probability k/n. The law of X is the integer product of (n−k + k·x) over loci, over the
   product of the n. E = sum of k/n. Upper p is the inclusive tail as a Fraction. Cut is the smallest X with
   tail at most 1/20; size is the tail at the cut.
6. Power at 4 times the odds: weights (n−k + 4k·x) per locus; tail at the cut. Compared as Fractions with
   4/5. The threefold figure uses 3k.
7. Margins hash: SHA256 of the UTF-8 repr of the sorted list of ((page, numeric locus), 1, n−1, k) with page a
   string and locus an integer. Variable loci are those with 0 < k < n.
8. Descriptive: short first count; shared subset (same page and numeric locus eligible in both readings),
   short last, short first and E; per-page short endings; coverage counts.
9. Toys: exhaustive rotations of small circles with ties and constant lists, joint law over all rotation
   combinations against the convolution; the swap of ends (counting the first token) must differ from the
   last-token count on some toy.
10. Sampled calls: Random(937) once, ZL then IT, null then plant, 200 draws per arm by randrange over integer
    weights in ascending X order, plant weights count·4^X; a call is X at least the cut.
11. Binomial check: probability of fewer than 160 plant calls in 200 at each reading's power, at 3× and 4×.

## Unstated steps taken (each swept one at a time into unstated.csv)

| Step | Default |
|---|---|
| Numeric folio | `f` digits [rv] optional digit |
| Locus kind | type C and subtype c |
| Comments | removed |
| Alternatives | first |
| Braces | contents kept |
| Other angle tags | left in the token |
| Empty tokens | dropped |
| Glyph scan | greedy as in item 4 |
| Short | at most 2 glyphs |
| Final word | last token |
| Hash input | list repr, page string, locus integer |
| Draw and call | randrange; X ≥ cut |

A convention that is found only by fitting to T937's numbers is labeled fitted, not independent.

## Outputs

scripts/t955_recount.py, scripts/t955_unstated.sh, results/t955/{plan.md, loci.csv, score.csv, checks.csv,
unstated.csv, README.md}.
