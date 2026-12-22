# T817: the length tie without ZL's doubtful spaces

**Supported.** Counting only touching words split by a certain space, ZL B still has E1 +.067 and D +.066 (p .001), over the floor of .0475. The tie is about 30% smaller than T806's +.095. A split that ZL marked as a certain space is invisible to this test.

![Length correlation by words apart](t817.svg)

## Results

| Reading | Eligible words | Pairs 1 apart | E1 | E2 | E3 | D | p (D) | Call |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| ZL, certain spaces only (the rule) | 15,363 | 11,899 | +.067 | +.010 | -.008 | +.066 | .001 | yes |
| ZL, doubtful spaces joined (beside) | 13,746 | 11,236 | +.074 | +.010 | -.001 | +.069 | .001 | yes |
| IT2a, all pairs (beside) | 15,066 | 12,540 | +.096 | +.008 | -.003 | +.093 | .001 | yes |
| ZL, all pairs (T806, for comparison) | 15,363 | 12,815 | +.095 | +.009 | -.012 | +.097 | .001 | |

## Gate (committed before the score)

200 runs each on exchanged words, ZL B. The call is D p <= .05, E1 >= .0475 and D >= E1/2.

| Arm | E1 | Calls | Bar |
|---|---:|---:|---|
| match across certain spaces only, E1 .07 | +.069 | 196 | >= 160 |
| 1,634 words cut in two, cuts marked doubtful | +.004 | 0 | <= 20 |
| nothing planted | +.000 | 0 | <= 20 |
| beside: the same cuts, doubtful pairs kept | +.070 | 199 | none |
| beside: the same cuts, a quarter marked certain | +.023 | 0 | none |

## Read it with these

- **Splits marked as certain spaces are invisible.** The split arm passes by construction, since its planted pairs are the ones dropped. It shows that the filter works, not that ZL marked every split.
- **Unmarked splits would need to be common.** With a quarter of the planted cuts unmarked, 408 words, E1 is +.023, under half the floor. D alone passes its test in 146 of 200 runs there.
- **The dropped pairs are unusually alike.** The 916 of 12,815 touching pairs with a doubtful space, 7%, carried about a third of T806's lag-1 total. This is arithmetic on the two E1 values, done after the score.
- **IT2a does not settle it.** It has no doubtful mark and shows the full tie. If its transcriber split words in the same places, the splits are in it too.
- **No placebo on real text in this gate.** T806's, on the same words and statistic, read E1 +.011 on pairs that never touch.
- **No pair jumps a dropped word.** The loader checks on every line that words and separators match one for one, so an unreadable word keeps its place (T809). T809's row for the T806 rule counts 12,725 B pairs in ZL. That was a reconstruction made before T806 froze; the script has 12,815.

## Files

| File | What |
|---|---|
| plan.md | rule fills and gate sizes |
| fixture.json, gate.json, score.json | outputs, rerun byte-identical |
| ../../scripts/t817_spaces.py, t817_run.sh, t817_graph.py | `t817_run.sh fixture\|gate\|score [OUTDIR]` |
