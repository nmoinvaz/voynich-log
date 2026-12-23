# T1421 plan: recount of T342 (near-repeats against the vocabulary's edit shape)

Written before any T342 value was recounted. Read so far: issue #1024, results/t342.md, T342's and
T1421's task rows, F341, and the header and character inventory of dl/ivtff/ZL3b-n.txt
(sha256 bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc).

## What is counted

For Voynich A, B and A+B:

- local near-repeats: words of 2 glyphs or more one edit from one of the previous 3 words in
  their paragraph;
- shares of those edits at the first glyph and at the last glyph;
- background end-edit share over all one-edit type pairs, weighted by the product of token counts;
- difference (local end share minus background share, points) and its 2,000-resample bootstrap
  95% interval over local pairs.

## Parse (blind choices; each unstated one is checked against the reviewed code afterwards)

1. Page header `<fN>  <! ... $L=A|B ...>` gives the language. Pages without `$L` are left out.
2. Paragraph text is every locus whose type letter is P (`@P0`, `+P0`, `*P0`, `=Pt`, `+Pb`, ...).
3. A paragraph starts at `<%>` or a new page and ends at `<$>`.
4. `<->` and `<~>` are word breaks. Every other `<...>` tag is removed.
5. `[a:b]` gives the first reading. `{xyz}` gives `xyz`. `@NNN;` is one glyph. `'` is removed.
6. Words split on `.` and `,`. A word holding `?` is dropped, so it takes no window slot.
7. Glyph units: `cth ckh cph cfh ch sh`, then single characters. Matching is case-sensitive.
8. One edit is one substitution, insertion or deletion of a glyph unit. Identical words are not.
9. Window: the 3 preceding words of the paragraph, short words included. A word counts once; its
   pair is the nearest previous word of 2+ glyphs at distance 1.
10. Edit position: for a substitution, the differing glyph; for an insertion or deletion, the first
    mismatch from the left, indexed in the longer word. First = index 0; last = final index of the
    longer word; otherwise inside.
11. Background: unordered pairs of distinct types of 2+ glyphs at distance 1, weight n(u)*n(v),
    token counts from the same paragraphs. A+B uses the pooled tokens.
12. A+B local pairs are A's and B's together.
13. Bootstrap: resample the local end-edit indicators with replacement, 2,000 times,
    `random.Random(1421)`; interval ends are sorted values 50 and 1949 (0-based), minus background.

## Tolerances

- Counts: exact. Shares, background shares and differences: equal after rounding to the printed
  1 decimal (`+0.0` and `-0.0` are equal).
- Bootstrap interval ends: |T342 - mine| <= 4*sqrt(SE_target^2 + SE_own^2) + 0.05 points, with
  SE_own = sd * sqrt(0.025*0.975/2000) / phi(1.959964), sd being the standard deviation of my 2,000
  resampled differences, and SE_target = SE_own * sqrt(2000 / target draws). Target draws is 2,000
  unless the code shows it ran another number.
- No interval value is a p or a share at 0 or 1, so the pooled-SE rule should not apply.

## Deciding rows

Every cell of the three Voynich rows of results/t342.md (count, first %, last %, background %,
difference, both interval ends) and the call. This includes every Voynich number in F341 and in the
issue's hypothesis. The planted-copier and T331 control rows are out of scope and do not decide.

## Decision

- Call: supported if the A+B difference is >= 10 points with its interval above 0; refuted if the
  interval's top is < 10; else undecided (T342's task row).
- Verdict: `supported` if every deciding value matches and my call equals T342's (refuted);
  `refuted` if one fails under the reviewed code's convention, with a concrete case; `undecided` if
  a check cannot run.
- If the logged values reproduce only with the loader as it ran when T342 was logged, judge under
  that loader and report the committed loader's values beside them.

## Runs

`nice -n 10 python3.14 -I -B scripts/t1421_recount.py`, twice, outputs compared with `cmp`.
