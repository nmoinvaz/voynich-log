# T1310 plan: independent recount of T348

Issue #913. Written before any count. Solver commit 73d38a1c; no script here calls the solver, so it
is not built.

## Independence

Read so far: T348's row and T1310's row in tasks.csv, results/t348_ZL3b-n.md,
results/t348_IT2a-n.md, F350 and issue #913. F350's limits cell names F353 (T357); its text was not
opened. No scripts/t348* or scripts/t343* file or log is opened before the first-pass counts are
pushed. I do not remember T348's code.

The issue names surface-laptop-4 and Python 3.10. The coordinator assigned it to the Mac mini with
python3.14.

## Run

`nice -n 10 python3.14 -I -B scripts/t1310_recount.py <dl/ivtff> <out>`, standard library only, one
process. Data: ZL3b-n.txt (primary) and IT2a-n.txt. Their sha256 go into the output.

## Parse

1. Page header `<fN>` sets the page. Lines `<page.n,XTt>` are loci; X is the locator, Tt the type.
2. Keep type P loci only. Other loci between them do not break a paragraph.
3. A paragraph starts at a line with `<%>`, ends after a line with `<$>`, and ends at a page change.
4. Remove `<!...>` comments, `<@H=..>` hand tags, `<%>`, `<$>`. `<->` is a stem gap. `<~>` is a plain word break.
5. `[a:b]` keeps the first reading. Braces are dropped, their content kept. `'` is dropped. `@nnn;`
   is one glyph.
6. `.` and `,` both split words.
7. Glyphs: cth, ckh, cph, cfh, ch, sh are one glyph each; every other character is one glyph.

## Pairs

Lower line b and upper line a are consecutive lines of one paragraph on one page. A pair is dropped
if either first glyph is `?`.

| Row | Pair |
|---|---|
| Line openings | first word of a, first word of b |
| Post-gap openings | a line splits at `<->` into blocks, empty blocks dropped; the j-th block after the first in b pairs with the j-th block after the first in a, first words |
| Word straight above | a and b have no `<->`; each word of b but the first pairs with the word of a that covers its first glyph's offset (glyphs from line start, spaces not counted); past the end of a, the last word |
| Same word index | a and b have no `<->`; word i >= 1 of b with word i of a, if a has one |
| Half a line to the right | as straight above, at offset (offset + L//2) mod L, L the glyph count of a |

## Statistic

- O: pairs whose first glyphs are equal.
- Null: permute the lower first glyphs among the pairs of the same row and page. 10,000
  permutations (10 batches of 1000, seeds fixed in the script).
- m, s: mean and sd of hits over the draws. O/E = O/m. z = (O - m)/s.
- Cross-check: exact mean and sd of the same permutation null (Hoeffding's formula).
- Halves: sorted page names shuffled by random.Random(348); the first half is half 1. One
  permutation run gives all pages and both halves.

## Tolerances

- n: exact.
- O/E: |T348 - recount| <= 3 * (O/m) * (s/m) / sqrt(1000) + 0.005.
- z: |T348 - recount| <= 3 * sqrt((1 + z^2/2) / 1000) + 0.05.
- The added 0.005 and 0.05 are half the reports' rounding unit.
- Half rows in the first pass: T348's split is unstated. The tolerance adds, in quadrature inside the
  3 SE, the sd of the half value over 1000 random splits (exact null per page). Once the reviewed
  code gives its split, the split is reproduced and the half rows use the permutation SE alone.

## Deciding rows

Judged under the reviewed code's convention wherever this plan and the code differ.

- ZL3b: O/E and z of all five rows (all pages); O/E and z of post-gap openings in both halves; n of
  all five rows.
- IT2a: O/E of all five rows; n of all five rows.
- F350's words: line openings O/E <= .5 and z <= -5 in both halves of both transcriptions;
  straight-above O/E > 1 in both halves of both transcriptions.

Every other number in the two reports goes into checks.csv marked non-deciding.

## Verdict

supported if every deciding value matches. refuted if one fails, with the concrete case. undecided if
a check cannot run.
