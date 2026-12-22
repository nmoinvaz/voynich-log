# T789 · Shared words after removing the unsupported plant pair

[Issue 392](https://github.com/nmoinvaz/voynich-log/issues/392) · [Plan](plan.md) · [Full table and gates](tables.md)

The estimated excess falls in both readings after removing f27r–f42r.
Removing the remaining arum pair, f28r–f42r, reduces it further.
About half of the original excess remains in each reading. The matched
control mean falls too. This is an exploratory sensitivity check
selected after T782 and T783. There is no new verdict.

| Set | Reading | Pairs | Excess | p | Gate |
|---|---|---:|---:|---:|---|
| Original | [ZL3b](a-ZL3b.json) | 14 | +.02824 | .04340 | Pass |
| Literal | [ZL3b](b-ZL3b.json) | 13 | +.02284 | .08829 | Pass |
| No arum | [ZL3b](c-ZL3b.json) | 12 | +.01452 | .19998 | Pass |
| Original | [IT2a](a-IT2a.json) | 14 | +.03276 | .02460 | Fail |
| Literal | [IT2a](b-IT2a.json) | 13 | +.02562 | .06419 | Fail |
| No arum | [IT2a](c-IT2a.json) | 12 | +.01656 | .16628 | Pass |

The statistic is the mean shared-token fraction of the shorter
page minus the matched-control mean. Each set gets its own null
draws using the unchanged T782 seed and rules. A group still shares
the same control pages across its pairs. The original candidate
pages stay outside the control pool even after being dropped.
The last set can differ from T782's leave-one-group-out column,
which reused columns of the original draws.

IT2a's first two rows are descriptive. The random-set check called
four and three of twenty sets respectively, above the limit of two.
The last IT2a row is at that limit. The literal assignment uses
the T783 [matrix](../t783/pairs.csv). T783 records the source spelling
“Asarium Europeum” at f27r and the alternative at f28r.

## Reproduction

From the worktree root with REPO pointing to the research archive and
DATA to the local dl directory, use the project Python environment.

```sh
nice -n 10 python3 -I -B scripts/t789_pairs.py "$REPO" "$DATA/bible" scripts "$DATA"
```

Both unfiltered gates and complete token blocks matched the archived
T782 values before running either subset. The two deliberate failures
(`pair` or `archive` appended to the command) stopped at the expected
checks. The repeated run reproduced the six JSON files and table
byte for byte. The earlier script is unchanged.
