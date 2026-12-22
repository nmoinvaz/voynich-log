# T765 plan: does a line's first word match the length of the first word above?

Written and committed with the power gate (`gate_ZL3b.json`, `gate_IT2a.json`), before
any observed correlation or second-glyph count. Computed so far: the fixture, pair and
stratum counts, the exchange null and the plants.

## Question

A line's opener ties to the opener above by first glyph (T658). If the glance carries
the form of the word above, the opener's length should also follow the length of the
opener above. If only the first glyph is taken, lengths are independent once the
first-glyph pair is held.

## Units

- Pairs: T343's line-opener pairs. Consecutive lines of one paragraph on one page; the
  lower line does not start a paragraph, the upper line does not end one. The upper
  line may be a paragraph's first line. The script keeps whole words and checks its
  first glyphs against `t343_stem_columns.pairs`.
- Opener: the line's first word as T328's loader returns it. Length: its glyph count.
- Classes: T658's 12 classes (`t658_screen.classify`).
- A and B (`$L`) apart. ZL3b-n primary, IT2a-n beside.

## Statistic

Spearman correlation of upper and lower opener length (tied ranks averaged, ranks
within the section). Null: the lower openers exchanged within page and lower
first-glyph class, so page and the first-glyph pair are held. 10,000 exchanges,
`Random(765)`. p = (1 + draws at or above the observed) / 10,001, one-sided because
the rule asks whether the observed exceeds the null. The simulated mean must match the
exact expectation within four standard errors.

Excess = observed minus exact null mean. Interval: 2,000 whole-page bootstrap draws,
`default_rng(765)`, percentiles 2.5 and 97.5 of the excess, ranks and expectation
recomputed on each draw.

## Power gate

Per section, 20 copies. Each copy is a fresh exchange with .05 of correlation added:
lower openers are swapped within strata, only in the direction that raises the
correlation, until it stands .05 above that copy's start. A copy is detected at
p < .05. The gate passes if ZL3b detects at least 16 of 20 in both A and B. The 20
unplanted exchanges give the false alarms.

"A correlation of .05 above the null mean" could also mean every copy set to exactly
null mean + .05. All 20 copies would then give one answer, so that is not the gate.
The gate table shows the size the observed excess must reach, to compare with .05.

## Verdict (ZL3b)

Taken in this order.

| Verdict | Rule |
|---|---|
| form carried | p < .05 in both A and B |
| untestable | gate below 16 of 20 in A or B |
| first glyph only | p >= .05 in both |
| mixed | anything else |

IT2a is scored the same way beside and does not change the verdict.

## Beside (no verdict)

1. The length test with openers exchanged within page only.
2. The second glyph's class: pairs whose openers share it (observed over expected) and
   the mutual information between the two classes, same exchange as the main test,
   one-sided. Pairs with a one-glyph opener are left out.
3. The rule's words also allow "hold the second glyph's class too", so the length test
   is repeated with strata of page, first and second class.
4. The main test with every word read as written (T762's loader), since T328's loader
   drops `?`, apostrophe and rare-glyph words, a head word among them.

## Fixture

Toy lines check the pairs (page change, paragraph start and end excluded). Ranks and
Spearman against hand values; the exact null mean against full enumeration; the
exchange keeps every stratum's lengths; a plant reaches its target; a bootstrap of
identical pages collapses to one value; the verdict table and the 16-of-20 line.
`--mutate=para` (lower line may start a paragraph), `class` (exchange ignores class)
and `cut` (15 of 20) each fail it.

## Run

`scripts/t765_run.sh gate`, commit, then `score`, then `report`. Up to 4 processes at
nice 10.
