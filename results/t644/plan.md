# T644 · Is the skew local to immediate neighbors? (#253)

Use T643's load, fixed lines and pooled A and B within ZL3b-n and IT2a-n.
Recover page, quire ($Q) and descriptive initials via T586's paragraph
builder on the same rows. Require identical q, ch and other sequences.
T586 selected q above ch on ZL, and T643 established the observed counts
on both readings. This is an exploratory follow-up on the same pages.

For each paragraph keep first, second and last fixed. F counts q above
ch, R the reverse, D = F minus R. Use inclusive upper tails.

1. Restrict T643's exact joint counts in each paragraph to arrangements
   with its observed F + R. Convolve the restricted counts across paragraphs
   and test F. Use the same procedure on every control text with its own
   neighbor totals. Fixed lines can favor one orientation.
2. Shuffle middle lines within consecutive blocks of three. Draw the length
   of an initial partial block uniformly from 0, 1 and 2 on each draw and
   paragraph. Clip the last block. Test adjacent D.
3. Under unrestricted within-paragraph middle shuffling, test D separately
   at distances two and three. Compare raw D divided by the number of all
   eligible within-paragraph pairs at each distance, including fixed lines.

Use 5,000 permutations per simulated null, plus one numerator and denominator.
Restart Random(644) per reading and pair. Reuse the same independent index
permutations for controls, data and omissions. Skip paragraphs lacking one
of the two glyphs in simulations only. Their pairs stay in denominators.
Omit each page and each quire in turn, giving the largest p for each test.
Repeat the three measures for o above q and d above q descriptively.

## Controls before scoring

Use a separate Random(644) for generation. Apply the coordinator's correction
on #253. Start from shuffled paragraphs. Use T643's conditional sampler for
20 ordered plants per reading at the observed total F (63 ZL, 62 IT2a).
For drift never condition on F, D or adjacency. Give shuffled middle lines
independent uniform keys in [0,1). Subtract strength from q keys and add
strength to ch keys, then sort ascending. Use strengths from 0 to 1 in
steps of .1, ending in a full sort. For each reading reuse 500 sets of
keys across strengths. Report mean F and D and choose the closest mean D
to T643's observed difference (40 ZL, 39 IT2a), breaking ties toward stronger
pull. Generate 20 fresh unconditioned drift controls at that strength.

Require both orientation and block p < .01 and a strictly larger D per
pair at distance one than at both longer distances for an immediate-neighbor
call. Require at least 18/20 such calls for ordered plants and at most
1/20 for drift in each reading. Verify the orientation distribution by
enumerating synthetic orders, check block boundaries and known distances,
and keep deliberate errors runnable. On failure withhold manuscript scores
and return nonzero. On success call immediate-neighbor if both readings
pass the same rule, drift if block p > .05 in both, otherwise mixed.
The issue calls the first outcome “eye on the line above.” The measures
cannot establish a physical act of looking or a meaning.
