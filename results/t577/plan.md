# T577 plan: when a word comes round again, the scribe copies the cipher already on the open sheet

Issue #193. Written and committed before any T577 text was made or scored.

## Hypothesis (the scribe's process)

The cipher scribe of T535 has one bifolio open and the Latin exemplar beside it. When the next Latin word is one he
has already enciphered on this sheet, he does not work it through the tables again. He finds it on the sheet and
copies the cipher words he wrote for it. Each sheet then settles on its own forms for its words, its two partner
leaves share them, and the reader, who only undoes the cipher, is unaffected.

## Can the evidence go both ways?

Yes. Copied forms may make partner leaves alike, as T303's word copyist does (-10.88), or a sheet's forms for Latin
words may be too small a part of its cipher words, or too alike between sheets, to move the excess.

## Copying rule, fixed

- **Plaintext word:** the exact Latin word form after the cipher's own cleaning (lower case, letters only, w as uu,
  j as i, k as c). No stemming. u and v stay as printed. A word that cleans to nothing does not exist.
- **Cipher form:** the cipher words he wrote for that Latin word: its pieces of one or two letters and the spelling
  of each, in order. A copy repeats both the cut and the spellings.
- **Which is copied:** the last complete form of that word on the open sheet (either leaf, any side, any foldout).
- **When:** at the first letter of a word found on the sheet, with chance c. The draw has its own generator.
  c 1.0 is registered, c .5 descriptive.
- **Card habit and chart:** a copied word bypasses both, including the redraw at a line start. It still enters the
  five words he keeps in view. A word not copied is enciphered as T535 does (chart, cards, h .4, five words per page).
- **Running together and line ends:** unchanged. They are matters of the pen at the moment of writing (f .08).
- **Sheet change:** cleared with the sheet. A word broken across two sheets is finished through the tables and is
  not remembered. A word broken across two pages of one sheet is remembered.
- **Reader:** unchanged. A copied form encodes the same letters.

## One change the rule forces: pieces stop at word ends

T535 cuts the letter stream into pieces of one or two letters with the Latin spaces dropped, so a piece can hold the
end of one word and the start of the next. Such a word has no cipher form of its own to copy. The T577 scribe
therefore cuts each Latin word by itself, by the same rule and seed 461 (single letter 17/36, the last odd letter
single). This gives more single-letter cipher words. To separate this from copying, a descriptive baseline arm
**c 0 with word-bounded pieces** runs on the same seeds. It takes no part in the decision.

## Fixed design

- Sheet-by-sheet writing in a shuffled stack within each quire (T554's mapping, as T567), tables revised per quire
  (r .05), s 2, edge-keeping strict revisions, f .08, m .25, q .70 (B) and .50 (A).
- Latin Bible, `vx.bible`, the first 60,000 words (Genesis on), first 56,000 letters.
- Seeds 870-874, A and B. One book per seed is A plus B.
- T567 and T554 code is imported, not edited. Only the function that places words on the page is rewritten.

## Measures

Partner excess and nesting slope (T554's `sheet_stats`), drift, the 12 T448 traits with per-seed miss lists,
near-repeat excess, share of Latin words copied and of cipher spellings copied, `gates.py` edge excess, singletons
and h2, word types per 10k, reader accuracy.

## Controls, run first

1. The new placing function with c 0 and T535's own pieces, byte for byte:
   - five-word memory, binding order, against the saved T535 B seed 610;
   - whole-sheet memory, sheet order, against the saved T567 B seed 820;
   - five-word memory, sheet order, seed 820, against T567's unchanged code run alongside. Main holds no saved text
     of this arm, which is why the two saved texts above are also checked.
2. T554's partner-excess code on the Voynich gives -12.12.
3. Word-bounded pieces join back to the same 56,000 letters.
4. Reader recovers at least 99% on every c 1.0 text (after writing, before scoring).

Any failure: control-failed, nothing scored. A descriptive text under 99% is flagged, not scored as evidence.

## Decision rule (issue #193), on c 1.0

- **Favored** if partner excess is inside -16.59 to -7.72 on at least 3 of 5 seeds, nesting slope below +6.47 on every
  seed, the drift trait matches on at least 3 of 5 seeds in A and in B, and median T448 misses are at most B 1, A 2.
- **Refuted** if partner excess is inside on at most 1 of 5 seeds.
- **Undecided** otherwise.

## Abstaining

Seeds are not replaced or added. A seed with no unambiguous spelling writes no text: control-failed. Anything chosen
after seeing results is labeled exploratory.
