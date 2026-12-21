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
