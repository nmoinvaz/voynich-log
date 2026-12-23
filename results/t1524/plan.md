# T1524 plan: T119's kept share with an interval (issue #1127)

Written and pushed before any count on the Bibles. It measures; nothing is read or decoded.

## Rule (from the issue)

Sense-unit-like if kept's interval lies at or under 50% and last info is at or over 1.0% in 4 or
more of 5 languages. Not sense-unit-like if kept's interval lies at or over 80% in 4 or more.
Otherwise undecided, including where intervals straddle a bar.

## Data and code

- Latin, Italian, German, Finnish and Vietnamese: `dl/bible/<Language>.xml`. Their sha256 go in
  `intervals.csv`.
- Called unchanged: `t117_122.verses` (verses of 3 to 15 words, first 4,000),
  `t106_verse.verse_pages` (30 verses a page), `mx.setup`, `mx.lines`, `t101_104.edge_info`.
  `mx.mi` and `mx.retention` are called only to check this script against T119.
- T119's scripts are used as a library, as the task brief allows. The issue text says not to
  import a reviewed task's scripts "for the recomputation"; this is a re-estimate, not a recount.
- Solver commit 73d38a1c (built; this task does not call it). python3.14, standard library, one
  process, nice -n 10.

## Estimator

- A pair is (last letter of a word, first letter of the next).
- Within pairs: every adjacent pair inside a verse. Across pairs: verse end to next verse start, on
  the same page, as T119.
- Excess: mutual information of the pairs minus its mean over shuffles of the second letters.
- Kept: across excess / within excess.
- Point estimate: all pairs, 1,000 shuffles a side.

## Last info

`edge_info(mx.lines(pages))[1]`: the share of last-letter entropy explained by the word's place in
its verse (first, middle, last). Verses are the lines. No shuffle. It is compared unrounded with
1.0%.

## Interval

- Blocks: 100 consecutive verses in file order of the chosen verses (40 blocks; Vietnamese has 34,
  the last with 58 verses).
- A within pair belongs to its verse's block. An across pair belongs to a block only if both verses
  are in it, so pairs spanning two blocks are left out of the replicates (they stay in the point
  estimate).
- 200 replicates. Each draws as many blocks as there are, with replacement.
- 100 shuffles a side in each replicate.
- 95% interval: the 2.5th and 97.5th percentiles of the 200 kept values, linear interpolation.

**Copies stay together.** A block drawn w times gives each of its pairs weight w, and a shuffle
moves the pair's second letter as one item of weight w. The issue does not say how to treat copies.
The plain way, listing each copy and shuffling the copies apart, inflates the real mutual
information but not the shuffled one. On synthetic pairs (3,900, 24 letters) the plain replicates
averaged about 0.08 bits above the point estimate at true excess 0.00, 0.03 and 0.10. Copies kept
together averaged within 0.003 bits. The plain interval is computed and reported beside, and does
not decide. If it gives a different call, the README says so.

## Seeds

Every generator is `random.Random(string)`, with tag `t1524|<Language>`:

| Use | Seed string |
|---|---|
| Block draws, all 200 in order | `<tag>\|draw` |
| Point shuffles | `<tag>\|point\|wi`, `<tag>\|point\|ac` |
| Replicate n, copies together | `<tag>\|copy\|n\|wi`, `...\|ac` |
| Replicate n, plain | `<tag>\|naive\|n\|wi`, `...\|ac` |
| Control set s | `t1524\|control\|<truth>\|s` as tag, and for drawing its pairs |

## Checks (`checks.csv`)

Per language: verse count, T119's last info and its kept (its code and seeds) against
`results/t117_122.md`; this script's mutual information against `mx.mi`; both pair counts. A failed
check stops the report until its cause is found.

## Control (`control.csv`, does not decide)

Synthetic verses with known kept of 50% and 80%: 10 sets each, 4,000 verses of 9 pairs, 24 letters,
100 replicates of 20 shuffles. Report how many of the 20 intervals cover the truth.

## Report

Per language: point kept, 95% interval, last info, where the interval sits against 50% and 80%,
the plain interval, and T1498's 1,000 seed sets (share at or under 50%, share at or over 80%). The
call by the rule. The unstated steps. Two full runs compared byte for byte.

## What can happen

Last info is already logged under 1.0% for Italian and Vietnamese, and T1498 gives 0.985% for
German. So at most 2 languages can count toward "sense-unit-like", and that branch cannot fire. Only
"not sense-unit-like" or "undecided" is reachable. The new information is where each interval sits.
