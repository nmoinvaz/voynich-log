## T1269 plan: recount of T409

Written before any word count. Issue #872.

### Sources read

`results/t409/t409.md`, finding F433 in `findings.csv`, and issue #872.
No T409 script or log is opened until the counts are committed and pushed.
F433's note cites T840 and T904; neither is opened before that either.

### Run

Mac mini, `python3.14 -I -B`, standard library, one process, `nice -n 10`.
The issue names surface-laptop-4 and Python 3.10; the coordinator moved the run here.

Data, in `~/Source/voynich-log/dl/ivtff`:

| File | sha256 |
|---|---|
| ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| IT2a-n.txt | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |

A first probe counted locus types and markup only (no words).

### What is counted, per transcription

1. Label words: eligible words and the share ending in y, n, r, l, m, s or g.
2. The share of label words starting with o.
3. Matched text: the same two shares over matched draws, and the 99% interval of the closer share.
4. The share of each closer and of the first glyphs o, d, y, ch, a, s, for labels and matched text.
5. The answer: `as text` if the label share is inside the interval, else `less` or `more`.

### Parse steps (primary reading)

t409.md states the closer set, the locus types, the matching key, the 300 threshold and 2000 draws.
Every other choice below is mine.

1. A locus line is `<page.n,xTy>`; its type is the letter T. Labels: L. Text: P, R, C.
2. `<->` and `<~>` break words. All other `<...>` tags are removed.
3. `[a:b]` takes the first reading. Braces and apostrophes are removed.
4. `@nnn;` is one glyph, never a closer, never o.
5. Words split on `.`, `,` and spaces.
6. A word containing `?` is dropped, in labels and text.
7. A closer is the last character. The first glyph treats ch, sh, cth, ckh, cph and cfh as units.
8. Illustration type is the page's `$I`; language is `$L`.
9. A label word's pool is all text words on pages of its `$I`. If that pool has under 300 words,
   the pool is all text words of its page's `$L`. If the page has no `$L`, all text words.
10. One draw takes, for each label word, one word uniformly with replacement from its pool.
11. 2000 draws, `random.Random(1269)` per transcription. Matched value: the mean over draws.
12. Interval: draws sorted, elements 10 and 1989 (zero-based).

### Variants (reported, never judged unless the reviewed code uses them)

`variants.csv` gives label count, closer share and o share under all 16 combinations of:
comma breaks or joins; `<->` breaks or joins; `?` words dropped or kept as nonmatches;
`@nnn;` words kept or dropped.

### Tolerances

Exact values: my value rounded to T409's printed digits equals T409's value.
Exact values are label word counts, label shares and the answer.

Draw-based values: matched shares and interval bounds.
T409 prints them rounded, so its value lies within h = half a unit of its last digit.
Pass if the distance from my value to [T409 - h, T409 + h] is at most 3 standard errors (SE).

* Matched mean: SE = standard deviation of my 2000 draws / sqrt(2000).
* Interval bound: SE = standard deviation of that bound over 1000 bootstrap resamples of my
  2000 draws, `random.Random(409)`.

`checks.csv` also flags draw-based rows that would fail without h.

### Deciding rows

Every number in F433, in both transcriptions:

* label word count, label closer share, label o share (exact)
* matched closer share, both interval bounds, matched o share (draw-based)
* label -n share (exact) and matched -n share (draw-based)
* the answer `as text`, and the directions F433 states: -y and -m higher in labels, -n lower

The other per-closer and first-glyph numbers in t409.md are compared and reported, not deciding.

### Decision rule (from the issue)

Where a parse step is unstated, the reviewed code's convention is taken, listed in
`unstated.csv`, and the numbers are judged under it.

* **supported**: exact values match and every deciding draw-based value is within tolerance.
* **refuted**: a deciding value fails under that reading, with a concrete case.
* **undecided**: a check cannot run.
