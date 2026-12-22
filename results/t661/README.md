# T661 · Do the seven opening pairs form longer runs?

**Pairs only** under the [registered rule](plan.md). In each reading the
number of three-line runs is within one run of the exact expectation
given adjacent pairs. The four-line counts are also compatible with the
shuffles. The evidence for unusual neighbors in [T658](https://github.com/nmoinvaz/voynich-log/issues/267)
does not establish an extended order down the paragraph.

![Observed triple counts and the exact spread given adjacent pairs](t661.svg)

| Reading | Triples | Exact mean | Shuffle p | Exact p | Four-line runs | Shuffle mean | Shuffle p |
|---|---:|---:|---:|---:|---:|---:|---:|
| ZL3b | 101 | 101.7772 | .633837 | .641259 | 8 | 6.9950 | .342966 |
| IT2a | 100 | 99.6131 | .517248 | .513329 | 8 | 6.3857 | .168383 |
| GC2a | 98 | 98.6379 | .633837 | .631934 | 8 | 6.6944 | .249675 |

Both primary triple p-values exceed .05. The decision uses inclusive
upper tails from 10,000 independent draws, adding one to both counts.
IT2a and four-line runs are descriptive. See the [generated tables](tables.md)
for sampler diagnostics, exact spreads, control counts and simulated means.

## What the test can distinguish

Count overlapping windows inside paragraphs, pooling A and B. A triple
uses two consecutive links from the seven, a quadruple three. Keep the
first, second and last lines fixed and preserve **every** directed pair
count within its own paragraph. The test looks for a tendency to join
the specified pairs into longer runs in the remaining freedom.

| Reading | Paragraphs | Order can change | Triple count can change |
|---|---:|---:|---:|
| ZL3b | 712 | 147 | 45 |
| IT2a | 746 | 143 | 43 |
| GC2a | 750 | 141 | 41 |

Most paragraphs contribute a fixed number. A small effect or one
confined to particular kinds of runs could go undetected. These
readings cover the same manuscript, and the same openings informed
pair selection. This test cannot establish how the scribe chose a
line opening.

## Sampling and checks

After the fixed first pair, take each class's successors in random
order and reject walks that stop early. Each complete string determines
one ordered list per class. Distinguishing repeated identical successors
would multiply the number of orderings by the same factor for every
string. This gives uniform independent draws without a burn-in period.
For small cases draw uniformly from all legal orders. Check endpoints
and the whole pair table on every generated order or every indexed
entry. The largest absolute lag-one correlation in either stream was
.0168. The streams also passed the mean checks.

| Reading | Target | Planted | Excess in null SDs | Detected | Pairs alone detected |
|---|---:|---:|---:|---:|---:|
| ZL3b | 128 | 128 | 7.419 | 20/20 | 0/20 |
| IT2a | 126 | 126 | 7.648 | 20/20 | 0/20 |
| GC2a | 125 | 124 | 7.484 | 20/20 | 0/20 |

The requested excess was 26 over the exact mean, rounded to a whole
count. GC2a reaches at most 124, so its plant used that upper limit.
For each planted draw, allocate the total across paragraphs in proportion
to the number of possible completions. Draw each paragraph uniformly
given its allocation, using enumeration, rejection or exact suffix
counts. All plants of a given reading have the same total by construction.
The repeats check feasibility and preservation of pairs. They give no
power estimate for smaller effects. The pairs-only controls use the same
pair tables with no constraint on triples.

## Exact check of the triple distribution

Label each remaining edge and represent the fixed first pair by an
edge from a dummy source to the second class. Retain whether that pair
is on the list. Mark k distinct junctions between successive qualifying
edges in every compatible way. Two marks can share the middle edge of a
four-line run. The seven directed links have no cycle, so each marked
chain contracts to one edge.

For each contracted graph, count labeled trails with the directed
[BEST theorem](https://mathworld.wolfram.com/BESTTheorem.html).
Close the walk with a fixed edge from its end to the dummy source.
Equivalently, use the outgoing Laplacian cofactor rooted at the end
times the factorial of its original outdegree and the factorial of
outdegree minus one at every other active vertex. Divide the sum over
markings by the factorial multiplicities of the original repeated edges.
A string with r triples occurs in this sum exactly binomial(r, k) times.
Subtract contributions from larger r in descending order, then convolve
the distributions across paragraphs.

The exact counts matched enumeration on all small indexed paragraphs and
500 additional synthetic examples. A separate direct window count uses
the same loader, lists the qualifying strings explicitly, and checks all
seven pair counts against [T658's table](https://github.com/nmoinvaz/voynich-log/blob/fcdec0b/results/t658/tables.md).
It recovered every triple and quadruple total.

## Reproduce

From the worktree root with NumPy, the local transcription caches and
the same inputs as T644 and T637, run the following commands.

```sh
PY=~/Source/negative-mass/.venv/bin/python3
DATA=~/Source/voynich-log/dl
REPO=~/Source/voynich-research
nice -n 10 "$PY" -I -B scripts/t661_runs.py "$REPO" "$DATA/bible" scripts "$DATA" | diff -u results/t661/tables.md -
nice -n 10 "$PY" -I -B scripts/t661_check.py "$REPO" "$DATA/bible" scripts "$DATA"
nice -n 10 python3 -I -B scripts/t661_graph.py
```

A fresh run reproduced the tables byte for byte. Append one option
to the indicated script's arguments to reproduce the deliberate failures.

| Script | Option | Rejected error |
|---|---|---|
| t661_runs.py | `--mutate=edge` | Extra edge |
| t661_runs.py | `--mutate=mix` | Repeated identical draw |
| t661_runs.py | `--mutate=mass` | Altered enumeration frequency |
| t661_check.py | `--mutate=reference` | Extra y above o |
