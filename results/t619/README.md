# T619 · What remains after matching lines

The next word begins with q about eight percentage points more often after the sh spelling than
after its ch twin even when the lines have the same share of q-initial words. See the
[controls and estimates](t619.md) and [prespecified rule](plan.md).

The line's q share alone cannot account for the contrast under the test's exchangeability
assumption. The contrast also survives matching by page in place of Currier section, though many
fewer words qualify. The change in the estimated gap after matching cannot be attributed wholly
to the line register because matching drops some words and changes the weights. The two
transcriptions cover the same manuscript. The test does not distinguish a writing habit from a
linguistic difference, and other features of a line could influence both marks and neighbors.

## Check

From the repository root, set REPO to the voynich-research checkout and DL to the local voynich-log
download directory. With both projects under ~/Source, run

```sh
REPO="$HOME/Source/voynich-research"
DL="$HOME/Source/voynich-log/dl"
nice -n 10 python3 -I -B scripts/t619_plume.py "$REPO" "$DL/bible" scripts "$DL"
```

Appending `--mutate=drop-pair` removed the planted pair effect. Both transcriptions then gave zero
pair detections in twenty draws and the script exited nonzero before scoring.

The loader and frame definitions come from T383. In particular, the loader skips unrecognized
words, so the next retained word may be farther away than one written space. T619 independently
computes the T383d2 gap via the centered count of marked slots followed by q. With a marked,
b unmarked, n = a + b and q such successors, the conditional permutation variance of that count
is abq(n−q)/(n²(n−1)). Sum those variances across groups. Divide the square root by the sum
of ab/n for the null SD of the weighted gap. This spread does not account for unmodeled
dependencies across slots.
