# T632 · Analytic opening counts (#241)

This is a new test after [T626](https://github.com/nmoinvaz/voynich-log/blob/f91dab1/results/t626/README.md). That control failure stands.
Use T611's ZL line sample and the same parameterized reader as T626 on IT2a.
Group each transcription's P lines by page and paragraph, beginning anew on a page
change, @ or <%>. Use the first readable word, all glyph lengths, retaining ligature
contents and taking the first alternative. Compare Currier A and B separately.

For each glyph y, t and ch, the probability of opening a shuffled line is k/n,
where k words of n on that line begin with that glyph. Add those probabilities for
the expected count and add p(1−p) for its variance under independent shuffling.
Accumulate exact fractions. Divide the observed and expected counts by the number
of words beginning with that glyph to obtain shares. Report z in units of the
analytic shuffle SD. A zero variance has no z score.

Before measuring IT2a opening shares, check each line up to eight words in each
reading against all permutations of word positions, including repeated values.
Check both moments for each target glyph. Test the enumerator with one known
line and require a dropped hit to fail. Require exact agreement of the ZL input
with T611 and mean simulated counts from the original T611 within-line draws
within 1% of analytic counts for each tested section, glyph and line group.
Stop if any control fails. Do not vary the seed or cutoff.

Decide on all lines and on later lines of each paragraph separately. Compare
IT2a's share to ZL using a relative tolerance of 20% and require both deviations
from their respective shuffled expectations to have the same sign. Replicated
if every comparison passes. Not replicated if the same glyph and line group
fail in both Currier sections, otherwise partial. First lines alone are shown
as context. This issue concerns opening shares only. The adjacent-line test
from T626 is separate. Both transcriptions describe the same physical pages.
