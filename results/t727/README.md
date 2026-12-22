# T727 · Uncertain gaps and line-edge length

**T667 treats a comma as a word boundary.** Its reader splits at commas
and periods before counting EVA glyphs. There is no internal comma in a
T667 word. The premise of the original question therefore fails. The
[approved comparison](plan.md) groups comma-linked pieces and tests
how much changes when they are joined.

**No target met both conditions** in ZL or GC. In both readings B's
paragraph-final excess changes little when uncertain gaps are joined.
Dropping whole lines with uncertainty anywhere gives a much smaller
estimate on the remaining subset. That selection can change which pages,
line lengths and word types contribute.

[All estimates and decisions](tables.md) · [T723](../t723/README.md) · [T711](../t711/README.md)

![B paragraph-final length when boundaries change and when lines are selected](t727.svg)

## Same lines with different boundaries

For each ZL sample, the gap column gives the percentage-point difference
between the target's chance of containing a join and the mean for other
readable groups on its line. D is the target length minus the mean of
the other lengths, in full-section continuing-line word SDs. All intervals
cover the middle 95% of 2,000 whole-page bootstrap draws.

| Target | Paired lines | Gap difference (95% interval) | Split D | Joined D | Joined minus split (95% interval) |
|---|---:|---|---:|---:|---|
| A continuing last | 827 | +7.96 [5.43, 10.48] | +.009 | +.152 | +.143 [.084, .204] |
| A continuing first | 812 | +.32 [−1.76, 2.49] | +.184 | +.155 | −.029 [−.077, .022] |
| A paragraph last | 137 | +6.49 [−.50, 13.22] | +.465 | +.532 | +.067 [−.102, .231] |
| B continuing last | 1,430 | +7.57 [5.71, 9.40] | −.245 | −.093 | +.153 [.102, .199] |
| B continuing first | 1,414 | +1.36 [−.03, 2.70] | +.148 | +.147 | −.001 [−.038, .035] |
| B paragraph last | 420 | +1.91 [−1.21, 5.23] | +.265 | +.238 | −.028 [−.103, .057] |

The largest ZL changes occur at the ends of continuing lines. In B the
joined estimate remains below zero, and its interval [−.163, −.024]
contains the half-size threshold of −.122. In GC the corresponding change
is only +.009 [−.029, .050]. The [grouped rule](tables.md#grouped-rule)
requires a positive gap difference interval and D intervals on strictly
opposite sides of half the original full D. No pair of D intervals clears
the second condition. This rule allows meaningful changes below the cutoff.

## Which lines remain?

Start from lines outside T723's unanimous sample. Keep the original word
boundaries and remove every line with a comma in any reading. This includes
lines also flagged unreadable. All eligible loci were present in the three
readings. GC uses its own T667 samples and scale with agreement attached
by locus. The [complete table](tables.md#removing-any-reading-uncertainty)
includes all targets, counts and intervals.

| Reading and target | Before removal D | Lines with marks | Marked D | Lines left | Remaining D (95% interval) |
|---|---:|---:|---:|---:|---|
| ZL A continuing first | +.223 | 438 | +.284 | 207 | +.095 [−.026, .222] |
| GC A continuing first | +.200 | 402 | +.238 | 188 | +.120 [−.001, .253] |
| ZL B paragraph last | +.338 | 245 | +.441 | 82 | +.031 [−.157, .212] |
| GC B paragraph last | +.231 | 267 | +.333 | 92 | −.064 [−.232, .092] |

The two targets above were selected after T723, which lacked power for a
robustness verdict. The intervals describe each subset separately. Longer
lines offer more chances for an uncertain mark. No adjustment for this
or a test of the difference between subsets was made here.

## Methods and checks

Keep T667's split filters, final and continuing samples, and T704 variant i.
Group the retained pieces using T711's flags. Count glyphs inside each
piece before joining. Omit unreadable groups without moving the target.
Require a readable target and at least one other readable group for the
paired comparison. In the split version keep all originally readable
pieces. For a target group any comma implies a comma immediately inward
from the original target. The [separate gap check](tables.md#uncertain-shares)
compares that separator with other readable adjacent separators directly.
Lines have equal weight. Draw pages with replacement using Random(727)
anew per sample, keeping all lines and pairing both versions within draws.

T667 full baselines and T723 gate and score tables reproduced. Every
split observation matched its original D. The retained and removed
means reconstruct the complement. A second run reproduced the full
tables byte for byte. Synthetic joins at both ends, chains, drawing
breaks, unreadables, selection overlaps, page weighting and strict
decision boundaries passed. Each deliberate error below stopped.

From the worktree root with NumPy and the T723 cache run

```sh
run_joins() {
    nice -n 10 ~/Source/negative-mass/.venv/bin/python3 -I -B scripts/t727_joins.py \
        ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl "$@"
}
run_joins control
run_joins score | diff -u results/t727/tables.md -
nice -n 10 python3 -I -B scripts/t727_graph.py
```

| Option to `run_joins control` | Failure |
|---|---|
| `--mutate=comma` | Lost first join |
| `--mutate=overlap` | Unreadable line retained despite a mark |
| `--mutate=threshold` | Wrong half-size threshold |
| `--mutate=prior` | T723 gate mismatch |
