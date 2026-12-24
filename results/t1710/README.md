# T1710 · Independent recount of T693's short last word

**Supported.** Rebuilt from the reports and then from the reviewed loader's conventions, the recount
reproduces every T693 value in 406 checks, 36 of them deciding, with 0 failures. The call under the
registered rule is shared. The call rests on ZL B hand 3 sitting exactly at the power cut (16 of 20),
and moves to untestable under two of four other bootstrap seeds (exploratory, below).

Hypothesis values reproduced: ZL hand 2 D -0.185135 (page interval -0.267962 to -0.094930 against
-0.266191 to -0.103101), hand 3 -0.317177 (-0.392530 to -0.241848 against -0.388998 to -0.237830),
hand 1 +0.025082 (-0.055804 to +0.101838 against -0.053957 to +0.105159). IT2a hands 2 and 3
-0.298892 and -0.440635, GC2a -0.230740 and -0.309899, exact to the printed digit.

[Plan and tolerances](plan.md) · [Blind pass](blind.csv) · [Checks](checks.csv) · [Run](run_keep.md)

## Deciding rows

ZL3b-B hands 2 and 3: pages, lines, null SD, mean D, mean/null SD, interval, power detections and
status, and the decision. Hypothesis values: ZL3b-A hand 1, IT2a-B and GC2a-B hands 2 and 3 means and
lines, and the three pooled gate numbers.

| Quantity | Match |
|---|---|
| Lines, pages, null SD, mean D, mean/null SD, 12 hand rows | exact to the printed digit |
| T667 line inventory, 6 readings (physical, no-last, split, unknown, short, final, main) | exact |
| Line inventory with assignment and omissions | exact |
| Calibration table (Random(663), 200 shuffles) | byte-identical; pooled mean -0.004628, variance 1.004565, max 1.73338 SE |
| Interval endpoints (2,000 page draws, stdlib not numpy) | within 0.69 of tolerance at most |
| Power detections and unplanted negatives | within 0.13 of tolerance at most; all 12 statuses equal |
| Min-upper and max-upper of the plants | within 0.93 of tolerance (GC2a-B hand 5, descriptive) |
| Paragraph-final rows | counts and means exact, endpoints within 0.61 |
| Decision, ZL B | shared, two testable hands, both intervals below zero |

Interval endpoints and plant uppers cannot match to the digit. The report's bootstrap used numpy's
generator seeded 663. This recount used the standard library's. Shuffles match exactly, since both
use Python's `Random(663)`.

## Blind pass

Only the report text and task rows were used. 200 of 316 checks failed and 24 of 34 deciding values.
Pages, gate statuses, pooled gate numbers and the call "shared" already held. The line counts did not
(ZL A hand 1: 1197 lines against 794). The cause is the unstated split rule and readability rule below.
GC also needs a mapping table that cannot be derived from the report.

## Unstated steps

| Step | Reviewed code's convention | Effect when guessed otherwise |
|---|---|---|
| Possible split | Next line's first word is dropped and this line skipped if previous last word + first word is more frequent in the section vocabulary than the first word alone, or the first word never occurs inside a line (section vocabulary counts words except first and last per line) | Blind: 1197 lines, not 794 |
| Readable word | Fully a-z after conversion. `?`, apostrophes and `@NNN;` make a word unreadable; unreadable last word is no-last, unreadable next-line first word is unknown | Lines |
| Paragraph blocks | New block on page change or on `<%>` or an `@` locus; final line is the block's last | Final counts |
| `{..}` | Letters kept (committed loader) | Deleted: 10 deciding checks fail, ZL only ([checks_delete.csv](checks_delete.csv)) |
| `[a:b]`, `<!..>`, separators | First reading; comments dropped; `.`, `,`, `<->`, `<~>` all split words | Lengths |
| Glyph units | cth ckh cph cfh ch sh count 1, other letters 1 | SD |
| GC rendering | Native units mapped to EVA by results/t442/t442b_tables.json, unmapped units unreadable, length in EVA glyphs. The T693 report names the mapping only as learned from ZL and IT | GC cannot be rebuilt without the table |
| Pages in scope | Page ids `f\d+[rv]\d?`: fRos is outside; f115r has no `$H`, so omitted from hand rows; IT2a has 2466 B lines | Counts |
| Hand source | ZL header for all three readings, no re-attribution | Rows |
| Bootstrap | numpy `default_rng(663)`, pages with at least one eligible line | Endpoints differ at the 3rd decimal |
| Shuffle stream | Python `Random(663)` per sample, lines in file order, sorted ascending before the shuffle | Calibration to the digit |
| Main-gate column | Power testable, 16 of 20 or more | none |

These are plan defects of T693 and T667, not failing checks. The `{..}` row matters: the logged values
reproduce only with letters kept. With letters deleted ZL A hand 1 has 804 lines and mean +0.020099.

## Exploratory

The bootstrap seed was varied after the main result. Hand 3's detections of 20 planted trials:

| Bootstrap seed | 663 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| ZL B hand 3 detections | 16 | 15 | 15 | 16 | 16 |
| ZL B hand 2 detections | 19 | 19 | 19 | 18 | 19 |
| Call | shared | untestable | untestable | shared | shared |

The observed hand 3 interval stays below zero for every seed. The "shared" label depends on a gate
that sits at its cut. T693's own table gives 16 of 20 for the same hand.

## Reproduction

```sh
nice -n 10 python3 -I -B scripts/t1710_recount.py dl > results/t1710/run_keep.md
nice -n 10 python3 -I -B scripts/t1710_recount.py dl brace=delete > results/t1710/run_delete.md
python3 -I -B scripts/t1710_judge.py results/t1710/run_keep.md results/t1710/checks.csv
```

Two runs and runs under PYTHONHASHSEED 0 to 4 were byte-identical. No set or dict order enters the
result. One run takes about 20 seconds.
