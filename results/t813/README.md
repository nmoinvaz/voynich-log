# T813 · Does the repeated-window excess survive different readings?

[Issue 416](https://github.com/nmoinvaz/voynich-log/issues/416) · [Plan](plan.md) ·
[Cells, controls and calls](tables.md) · [T790](../t790/REPORT.md)

**No.** Choosing the second branch at every alternative is enough to move ZL3b B
below the comparison bar. Its observed number of repeated three-word windows
actually increases. The upper end of the shuffled counts increases more.

| B reading choice | ZL X | ZL null mean | ZL bar | ZL margin | IT X | IT null mean | IT bar | IT margin |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| V0 Original | 120 | 96.15 | 114.50 | +5.50 | 112 | 96.60 | 109.20 | +2.80 |
| V1 Second | 122 | 102.65 | 129.35 | −7.35 | 112 | 96.60 | 109.20 | +2.80 |
| V2 Question | 120 | 97.35 | 110.20 | +9.80 | 112 | 92.15 | 105.25 | +6.75 |
| V3 All | 120 | 96.65 | 111.70 | +8.30 | 112 | 92.15 | 105.25 | +6.75 |
| V4 Second then question | 122 | 99.60 | 114.25 | +7.75 | 112 | 92.15 | 105.25 | +6.75 |

A repeated window contributes one to X if the same three words occur on at
least one other page of the cell. The bar is the linear 95th percentile of 20
shuffled counts. Each page keeps its word pairs, including pairs involving a line
break. These are comparisons of X with its own cell's null. A margin is X minus
the bar. It is not an uncertainty interval. The tail estimate uses few draws.

Only V1 in ZL3b B misses. T790 calls that variant mixed. All other runs retain B
alone above in both readings. Pooled X always clears the bar. A never does.
Every gate detected all 20 plants. Every required pooled control passed.

**None of the windows removed by barriers contributed to the observed cross-page count.**
Within a given branch choice, a barrier only removes windows. It cannot make a
surviving string occur on another page or create a new window. The ordered-window
check verifies this subset relation. X is unchanged in each cell for V0 versus
V2 and V3, and for V1 versus V4. Thus even the larger removal of 195 pooled ZL
windows and 69 pooled IT windows in V3 leaves the observed counts intact.

V1 and V4 give the same ZL B count and opposite calls. The changed bar is enough
to explain the reversal. The registered runs alone cannot separate sensitivity
of the null to the page layout from sampling variation in its upper tail.

## Checks and limitations

The wrapper runs [the original T790 script](../../scripts/t790_phrase.py) unedited
in the same process, with its original plan, hash, seed, gate, control and score
phases. Its gate also writes counts. All 21 original JSON files matched byte for
byte through the wrapper before any variant. Each variant has its own gate,
controls and score files. The gate and controls were committed before scoring.
Both Latin texts are required in the pooled layouts. The A and B controls are
shown separately.

V1 takes the second choice at all 817 ZL groups, including the three ternaries.
This is one joint choice. T807 measured a union of individual changes. IT2a has
no bracket choices. V2 splits at omitted words containing a question mark.
V3 splits at every omitted nonempty word. V4 selects V1's branches first, then
applies V2. Adjacent omissions leave a single break between surviving runs.
The original treatment of drawing gaps is unchanged.

Barriers become line breaks in the temporary transcription. They can change
the shuffled graph and the layout used for controls as well as the observed
windows. The wrapper checks page membership and ordered words against the
corresponding unsplit file. It also compares every surviving window in order
against a second reconstruction from the span between its endpoints.
T809's plain phrase rows at [b2655afb](https://github.com/nmoinvaz/voynich-log/blob/b2655afb2b9e92c1f3c1d4bcab8753dd97f3761e/results/t809/units.csv) give the independent V2 and V3 totals.
The IT2a checks compare V1 with V0 and V3 and V4 with V2.

A broken barrier fails the synthetic fixture. The repeat pass reproduced the
JSON files, the original plan and its checksum, and the input manifest for
each run byte for byte. Input digests are in
[V0](V0/inputs.csv), [V1](V1/inputs.csv), [V2](V2/inputs.csv),
[V3](V3/inputs.csv) and [V4](V4/inputs.csv). No transcription text is committed.

## Reproduction

Run from the worktree root. Set DATA to the local download cache. Only the
input files under ivtff, bible and pliny are read. The temporary working
directories are created under results/t813.

```sh
DATA="$HOME/Source/voynich-log/dl"
for v in V0 V1 V2 V3 V4
do
    nice -n 10 python3 -I -B scripts/t813_variants.py "$DATA" gate "$v" || exit 1
    nice -n 10 python3 -I -B scripts/t813_variants.py "$DATA" score "$v" || exit 1
done
nice -n 10 python3 -I -B scripts/t813_variants.py "$DATA" verify V0 V1 V2 V3 V4
nice -n 10 python3 -I -B scripts/t813_report.py
```

For the deliberately failing check use `--mutate=gap` in place of the phase and variant.
