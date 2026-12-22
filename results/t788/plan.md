# T788 plan: does a word keep its d form in Claston's alphabet?

Committed with the gate. No statistic has joined a real form label to a word type. The labels' totals per stratum feed the gate.

## Units

- Text: `GC2a-n.txt`, paragraph loci, read with the T442b table (`results/t442/t442b_tables.json`, `GC`). sha256 starts `b09570cb6c99`.
- Forms: v101 `8` (main), `7` and `6` (minority). Loci counts reproduce: 9,429, 2,370, 88. They are the same whichever reading of `[a:b]` is counted.
- Words: the first reading of `[a:b]`; braces and apostrophes removed; `.`, `,`, spaces and `<->` split words. A word with any glyph the table cannot read is dropped.
- Word type: the EVA spelling, so both forms of `d` fall in one type.
- Context: previous and next EVA glyph in the word, line position (first, middle, last word), and whether the line starts a paragraph.
- Stratum: page x context. Strata with one word type carry nothing and are dropped.
- Halves: quires A B C D E F G H I J K L M N O Q S T, alternate ones in that order.

## One token per word, line and glyph context

The filed rule does not say this. The proposal did, and the filed counts (8,077 tokens, 117 types covering 5,527, share .229) assume it. The script keeps one `d` token per word type, line, previous glyph and next glyph, the last one on the line. All four filed counts reproduce with it.

## Statistic

For each word type with 3+ tokens in each half, and in each half: z = (O - E) / sd of its minority count. S = the sum of z_A x z_B.

E and sd are the exact mean and standard deviation under the within-stratum shuffle, including the finite-population term. The fixture checks them against shuffles. p = (1 + shuffles with S at least as large) / 10,001, one-sided, from 10,000 shuffles.

Seeds come from `Random(788)` for the fixture, `Random(789)` for the gate and `Random(790)` for the score.

## Gate

200 stand-in runs per arm, all scored against one set of 10,000 shuffles. Planted labels keep each stratum's share on average.

| Plant | SD (logit) | Bar | Called |
|---|---:|---|---:|
| word preference | .5 | >= 160 | 200 |
| none | 0 | <= 20 | 10 |
| local copying, page x word | 1 | <= 20 | 20 |
| line drift | 1 | <= 20 | 3 |

**Passed.** Local copying sits at its bar: under that much local copying the test calls about 10% of the time, not 5%. A p just under .05 would be weak evidence.

## Verdict rule

- Supported: one-sided p <= .05.
- Refuted: otherwise. It covers preferences of about SD .5 or larger only.
- A positive shows that the forms are tied to words in Claston's reading. It does not show that EVA counts are wrong.
