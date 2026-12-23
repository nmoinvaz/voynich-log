# T1261: independent recount of T622

Fixed before any count. Sources read: results/t622/plan.md, t622.md, controls.tsv and F695, plus
the raw IVTFF files. No T622, T385 or T337 code or other output is opened until the blind counts
are committed and pushed.

## What is counted

For ZL (ZL3b-n.txt) and IT2a (IT2a-n.txt), Currier B paragraph text:
eligible one-offs, selected count (top 5% by E1), centered same-page pair excess per 1,000,
upper-tail p; the same for types used 2-4 times; and the planted controls (20 seeds, 3% and 1%,
concentrated and even).

## Parse steps (blind reading; all unstated in T622's plan unless marked)

1. Page = `<fNN...>` header. B = header `$L=B`. Section = `$I`.
2. Paragraph text = loci whose type starts with P. A paragraph starts at `<%>` and ends at `<$>`;
   its first line is the line holding `<%>` (stated: first lines are excluded from ranking).
3. Delete `<!...>` comments, `<%>`, `<$>`. `<->` and `<~>` separate words. `.` and `,` separate
   words. `[a:b]` takes `a`. `{}` braces are dropped, letters kept. `'` is dropped.
4. A word holding `?` or `@NNN;` is unreadable: it keeps its place in the line, is not counted as a
   type, is not eligible, and gives no junction.
5. Glyphs: cth, ckh, cph, cfh, ch, sh are one unit each; else one EVA character.
6. Full B counts (first lines included; stated) are over all readable paragraph words.
7. E1 for word w between L and R on one line (all three readable):
   log P(first R | last L) - log P(first w | last L) - log P(first R | last w),
   from all adjacent readable pairs in B paragraph lines, add-0.5 smoothing.
8. Eligible: not the first or last word of its line, line not a paragraph first line (stated),
   scorable. Exposure positions = all eligible words of any frequency (stated: mid-line positions).
9. Rank one-offs by E1 across B, ties broken by a seeded draw (stated); take round(.05 n) (stated).
10. Statistic (stated): sum over pages of each section of c(c-1) - 2(m-1)cp + m(m-1)p^2, divided by
    the sum of m(m-1), times 1000. p = (1 + draws >= observed)/1000 over 999 draws of m positions
    per section without replacement.
11. Controls (stated): body = paragraph lines after the first. Shuffle body lines among body slots
    within section. Insert round(N r/(1-r)) new words (N = body words), so they make the share r of
    the resulting body. Each is the first half (len//2 glyphs) of one existing type plus the rest of
    another; collisions rejected. Gaps are distinct places between two words of a body line; the
    concentrated arm uses a random round(0.2 pages) of the pages that have such gaps. Recount and
    rescore. Flag = excess > 0 and p < .01.

## Tolerances

Exact (must match exactly, at the precision T622 prints):
eligible counts, selected counts, inserted counts per seed, and the excess (3 decimals in t622.md,
1 decimal in F695). If equal E1 scores straddle the top-5% cutoff, the excess depends on the tie
draw; then it matches only if the reviewed code's tie convention reproduces it exactly, and the
spread over my own tie draws is reported.

Draw-based:
- p: |T622 - mine| <= 3 sqrt(p(1-p)/999), p = my value.
- detection count k of 20: |T622 - mine| <= 3 sqrt(20 q(1-q)), q = (k+0.5)/21, k = my count.
- gate claims (>=16 concentrated, <=2 even, both readings): must hold in my runs.
Per-seed excess and p in controls.tsv are single realizations of T622's own random plant and are
not compared one by one.

## Decision (from the issue)

supported: all exact values match and every draw-based value is within tolerance, under the reviewed
code's convention for unstated steps. refuted: one fails under that reading, with a concrete case.
undecided: a check cannot run. Steps where the blind reading differs from the reviewed code are listed
in unstated.csv with their effect.
