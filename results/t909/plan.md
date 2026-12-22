# T909 · Independent recount of T897

[Issue 512](https://github.com/nmoinvaz/voynich-log/issues/512). Written before any check ran.
Only the survey of tag types and the upstream plan texts was read. No T897 code was opened.

## Inputs

Read from `results/t897/plan.md` and `README.md` for the rule, and from the plans of T442, T632, T653,
T709, T745, T847 and T862 for terms those two files cite. Python 3.10 standard library, one process,
below-normal priority, no random numbers. Data: `dl/ivtff/ZL3b-n.txt`, `IT2a-n.txt`, `GC2a-n.txt`
(sha256 as in `results/t847/sources.csv`). GC is used only for token counts in the parent.

## Rule as recounted

1. Parent. ZL P loci on A and B pages (page `$L`). Match IT2a and GC2a by page and numeric line
   number. Keep lines whose token counts are equal and positive in all three readings, counting
   unreadable tokens. Expected 1,960 keys, 850 A and 1,110 B.
2. Eligible lines. At least 3 slots, every ZL word and every IT word entirely a-z. Lines whose glyph
   streams differ stay.
3. Slot flag. ZL and IT word strings differ at the same one-based index.
4. Targets and controls. Last slot against internal slots (2 to n-1). First slot is excluded from
   the last-versus-internal contrast. First-versus-internal uses slot 1 against 2 to n-1 and excludes
   the last slot. Internal words are the controls.
5. Strata. Page, atomic glyph count, T745 right class of the word's first glyph, T745 left class of
   its last glyph. The feature reading is ZL (decision) or IT (side by side). Atomic glyphs are ch, sh,
   cth, ckh, cph, cfh and every other single letter, scanned left to right, longest first.
6. A stratum is informative if it has targets and controls and 0 < flags < slots. Others are dropped
   from the test. Matched counts are those in informative strata.
7. Statistics. Expected flagged targets = sum a*d/n. MH odds = sum(ad/n) / sum(bc/n), with a/b the
   flagged/unflagged targets and c/d the flagged/unflagged controls. Upper p = P(X >= observed) from
   the convolution of per-stratum weights C(a,x)*C(b,d-x), in exact integers.
8. Rows. {ZL3b, IT2a} x {last, first, T653 subset of last, last without T847 balanced shifts}.
   T653 subset: lines also holding a readable first slot and a readable later slot in all three
   readings (that is T653's rule, applied to the parent). Balanced shifts: lines in the eligible set
   with equal concatenated glyph streams and equal counts whose word spans differ at some index.
9. Extra: exact null rejection and power at odds 2 per frame, from the same margins, with cutoff the
   least x with P(X>=x) <= .05. Compared with `results/t897/gate.csv`.

## Compare

Every row of `results/t897/score.csv`. Counts exactly, expected and MH to 3 decimals, p to 3
significant figures. Row counts of lines, targets, controls and informative strata also.

## Unstated steps

The plan leaves these open. Each takes the first convention below. If the 1,960 parent keys or any
published number fails, I try the alternatives in this order, one at a time, and log each in
`unstated.csv` with the effect. A number counts as reproduced only under the stated first
convention, or under a convention that T897's code is later shown to use (read after the recount).

| # | Step | First convention | Alternatives |
|---|---|---|---|
| U1 | Token separators | `.`, `,`, `<->`, `<~>` all split | comma joins; drawing marks join |
| U2 | Line key | page id + numeric part of line id; P type only | include other types |
| U3 | Alternatives `[a:b]`, ligature `{..}` | first alternative; ligature content kept | second alternative |
| U4 | Comments `<!..>`, `<%>`, `<$>` | removed | none |
| U5 | Unreadable | any character outside a-z after U3 | none |
| U6 | Section | page `$L` A or B, ZL | none |
| U7 | Glyph tokenizer | greedy, cth/ckh/cph/cfh, then ch/sh, then letters | ch/sh only, benches split |
| U8 | Class of a word edge | first glyph by T745 right column, last by left column | swapped columns |
| U9 | Empty tokens | dropped | kept as slots |
| U10 | Balanced shift | equal stream, equal counts, spans differ | T847 offsets.csv lines |

## Verdict rule

Supported if every decisive number reproduces: the ZL and IT last rows (counts, expected, MH,
p). Refuted if a decisive number fails under that reading, with a concrete case at file:line in
`checks.csv`. Undecided if a check cannot run. Descriptive rows are reported but do not decide.

## Replay

```sh
python3 -I -B scripts/t909_recount.py ~/Source/voynich-log/dl results/t909
```

Two runs must give byte-identical tables.
