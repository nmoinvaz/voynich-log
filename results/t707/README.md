# T707 · The middle has the highest testable ratio

**Mixed under the registered rule.** In ZL, the seven pairs occur about
equally often from the second line to the third and in the middle of
paragraphs. The mix of opening glyphs makes them more likely by chance
at 2→3. That lower middle baseline accounts for almost all of the ratio
gap. The gap does not by itself show that the writing habit grows stronger.

| ZL position | Pairs / transitions | Observed share | Expected share | O/E | 95% page interval | Gate margin |
|---|---:|---:|---:|---:|---:|---:|
| 1→2, descriptive | 23 / 711 | 3.24% | 1.45% | 2.23 | 1.38 to 3.09 | −2 |
| 2→3 | 164 / 649 | 25.27% | 18.74% | 1.35 | 1.23 to 1.47 | +32 |
| Middle | 373 / 1,459 | 25.57% | 14.23% | 1.80 | 1.67 to 1.92 | +57 |
| Last | 87 / 492 | 17.68% | 10.97% | 1.61 | 1.37 to 1.81 | +9 |

![Observed and expected shares with ZL page intervals](t707.svg)

The 2→3 interval lies below the middle interval. The last overlaps the
middle. This rules out the registered “even” call over testable positions.
The first transition has the largest point ratio and the lowest observed
share. Its gate failed in all readings, so the test cannot call the pattern
front-loaded. The two later positions with nearly identical raw shares also
show up in IT2a and GC2a. These are readings of the same pages.

## Why the first position is descriptive

The [power check](gate.md) tests the detectability of a ratio of 1.37.
At 1→2, all three planted counts fall two below the minimum significant count.
ZL's actual count is larger and clears that cutoff. The original gate still
applies. With the same target on every trial, the twenty trials check that
the swaps reach it and that it clears the cutoff. They cannot estimate
detection probability when the size of the effect varies. The gate was
committed at `1cafa10c` before observing the counts.

| Reading | First transition on all pages | First transition on pages with breaks | Across a break |
|---|---:|---:|---:|
| ZL3b | 2.228 | 2.235 | 1.203 |
| IT2a | 2.564 | 2.596 | 1.357 |

These are ratios. The restricted comparison reproduces [T705](https://github.com/nmoinvaz/voynich-log/issues/308).
The [tables](tables.md) give all counts, expected and observed shares, ratios
and page intervals by reading and language, plus the seven individual pairs.

## Scope and checks

Use [T658's seven pairs](../t658/tables.md#replications) and twelve classes.
Each transition is counted once. The first two transitions have priority,
so the last category requires at least four lines. The middle requires at
least five. These categories draw from different paragraph lengths.
Repeated paragraphs on a page stay together in the bootstrap.

The null fixes upper openings and exchanges lower openings within position,
Currier language and section. Middle positions share one pool per language
and section. T658 used a different shuffle that kept lines together and
fixed the first, second and last lines. The two ratios use different baselines.
In this test a middle line can supply both an upper slot and a lower slot.
The upper-tail p-values describe this exchange model. The seven pairs were
selected using the same readings. No correction for that selection is implied.

Page intervals are percentiles over 2,000 resamples with the expectation
recomputed from the opening inventories each time. All draws had positive
total expectations. Each set of position counts summed to the published
T658 totals for all seven pairs. The simulation means agreed with the exact
expectations. The score reproduced the gate and a second run reproduced
the full tables byte for byte. See the [plan](plan.md) for all thresholds.

## Reproduction

From the worktree root, with NumPy and the T637 inputs, run

```sh
run_position() {
    nice -n 10 ~/Source/negative-mass/.venv/bin/python3 -I -B scripts/t707_position.py \
        ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl "$@"
}
run_position fixture
run_position gate | diff -u results/t707/gate.md -
run_position score | diff -u results/t707/tables.md -
nice -n 10 python3 -I -B scripts/t707_graph.py
```

The toy checks caught each deliberate error. Append one option to
`run_position fixture` to reproduce the failure.

| Option | Check |
|---|---|
| `--mutate=role` | Short-paragraph priority |
| `--mutate=mean` | Exact mean against enumeration |
| `--mutate=plant` | Planted count |
| `--mutate=page` | Page weights against literal duplication |
