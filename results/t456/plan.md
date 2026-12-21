# T456: edge MI and singleton share as pass/fail gates (issue #72)

Source: Rozanova & Temerev, arXiv 2608.17096 (unreviewed). Read from the arXiv HTML.

## Hypothesis
A scribe's process that produces Voynich text must leave two marks: the first glyph of the next
word takes information from the last glyph he just wrote, and most word forms he writes are
written only once. Timm's copying generator and the Naibbe cipher lack at least one of the two.

## Step 1: replication (positive control, run first)
The paper states: ZL3b paragraph loci; composites cth ckh cph cfh ch sh iin in ee as one symbol;
32,747 tokens on 3,950 lines; edge MI = MI(last glyph; first glyph of next token in the line)
minus its mean over 100 within-line token shuffles; singleton share = types seen once / types.

Variants to compare: paragraph loci or all loci with labels; raw, pair-shuffle excess
(`gates.edge_excess`) or within-line-shuffle excess; paper composites, gate glyph tokens or single
EVA characters; all tokens or the first 32,747.

Pass: ZL edge MI .18-.21 bits and singleton share .66-.73 at a stated token count.
If no stated definition passes, control-failed: nothing else is scored.

## Step 2: scoring
Texts: Voynich ZL all, A, B; IT2a; GC2a (v101 alphabet, one character per symbol); Timm; Naibbe;
Latin Bible and Pliny plain, light and heavy (T448 `abbreviate`); Italian Bible plain. Latin and
Italian lines come from `scorecard.wrap_into` on the Voynich paragraph layout.

## Rule (fixed)
A text passes if both edge MI and singleton share are within 25% of the Voynich ZL value
(|x - v| <= .25 v) at equal token count. Equal count = the first n tokens of each, n = the shorter
of candidate and reference. Comparisons against A, against B and at a common 10,000 tokens are
also reported; the verdict uses the ZL-all comparison.

The gates are accepted if ZL replicates and Timm and Naibbe each fail at least one gate. If either
passes both, the gates do not separate them.

## Abstaining
Fewer than 5,000 tokens in a candidate: print the values but give no pass/fail.

## Chosen definition (written after step 1, before any other text was scored)
Step 1 (`replication.md`, rows finished so far): every variant on ZL paragraph loci gives within-line
excess .179-.191 bits and singletons .677-.680.

- ZL3b, paragraph loci, all lines, no labels.
- Edge MI: MI(last symbol of a word; first symbol of the next word in the same line) minus its mean
  over 100 shuffles of the word order inside each line (the paper's stated null).
- Voynich symbols: the `gates.py` glyph tokens. The paper also joins iin, in and ee, which moves the
  value by .002; that would join letters in the Latin controls' alphabet too, so it is not used.
- Other texts: their own letters or signs; generated files: symbols as stored.
- Voynich value at 32,747 tokens: .186 bits, singletons .677 (paper: .197, .697 of 7,022 types; we
  count 6,684 types, so their token cleaning differs a little).

Lines: Timm keeps its own lines. Naibbe (its file lines are not manuscript lines), Latin and Italian
are poured into the Voynich paragraph layout with `scorecard.wrap_into`. Timm poured is also shown.
