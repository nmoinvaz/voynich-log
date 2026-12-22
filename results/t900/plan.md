# T900 · Does an isolated question mark lie at a word edge?

[Issue 503](https://github.com/nmoinvaz/voynich-log/issues/503). Base 39d5d1af
predates the T898 merge. Use the same T442 parser with fRos admitted. Use the first
alternative and break at commas and both drawing marks. In each reading keep P tokens
matching [a-z?]+ with exactly one ? and at least three atomic glyphs. Count ? as one
unit. Use vx.glyphs on either side. An unreadable mark may stand for any amount of ink.

Hold each token and its length n fixed. Uniform placement gives edge probability 2/n.
Convolve the counts using T862. Decide on the inclusive upper tail for the sum of
first and last positions, p ≤ .05. Report the two ends separately and repeat on
numeric pages as descriptive checks. Both readings significant gives supported,
one gives undecided, neither gives refuted at threefold edge odds only.

### Controls before scoring

Match the pilot length hashes. The gate reads only lengths for real words. Enumerate
every placement in a tiny sample and check exclusions, compounds, reversal, moving
a mark inside, and the dropped-last mutation. With Random(900) use ZL then IT,
unit odds then threefold within each. In each of 200 draws per arm, use ascending
length order and sample one slot per word with weight equal to the odds at each
edge and one inside. Require exact null probability ≤ .05 and ≤ 16 null calls,
power ≥ .80 and ≥ 160 planted calls in both readings. A failure means control-failed.
Commit the controls before measuring positions. Require byte-identical replay.
