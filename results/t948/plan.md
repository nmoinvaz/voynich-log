# T948 · Did the marginal signs stay the same?

[Issue 551](https://github.com/nmoinvaz/voynich-log/issues/551), base ee042173.
This is a census of recorded signs. No body text comparison or interpretation.

## Positions and readings

Use T442 on dl/ivtff/ZL3b-n.txt. Freeze L0 immediately followed in parsed
record order by =P0 on the same page. Number all P records on each page
starting at one. Use the following P record's ordinal to identify the
historical .L.<number> within that page, edition and witness. Never close
a gap in the numbering or realign by content. Exclude f11v's isolated dd.
Only modern records and historical locator IDs were inspected before filing.

| Page | Frozen positions |
|---|---:|
| f49v | 26 |
| f76r | 9 |

Compare T748's E3 through E6 separately. Use T442's primary alternative
and T748's native units. T748 removes brace comments and alignment fillers
in the interlinear. Preserve case. High codes count as one unit with no
substitution. Only a single lowercase a–z unit at a unique key on both
sides is comparable. Distinguish absent records, duplicate keys, unreadable
or empty signs, multiple units, high codes and other nonplain units.
Report extra historical keys. Separately report literal equality for
unique single units including high codes, excluding unreadable placeholders.

## Gate and decision

Verify T748's manifests and save the hashes. Require both inventories,
a round trip through the historical parser using synthetic records built
from ZL alone, and interleaved toys with a skipped ordinal, comment, high
code, padding, duplicate, changed sign and omission. A one-row shift
must fail. Check both decision cutoffs including equality. Gate miss
means control-failed. Commit gate results before comparing editions.

Only E6 F decides. Require at least 80% coverage of ZL's plain positions
on each page or return undecided. Supported if at least 90% of pooled
comparable positions agree exactly, refuted otherwise. Use integers for
both comparisons. Report the other witnesses descriptively. Editions
and witnesses may overlap. Agreement cannot establish accuracy or
independent transcription.
