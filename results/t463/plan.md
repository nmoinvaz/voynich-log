# T463 plan: Zattera's 12-slot grammar on ZL3b and GC

Written before any share was computed on ZL3b, GC2a or IT2a.

## Hypothesis
The slot grammar (86.6% of tokens, 51.3% of types regular) is a property of the text, not of one transcription.
A scribe writing words glyph by glyph in a fixed column order would give the same shares whoever transcribes them.

## Strongest alternative
The shares are a product of Zattera's reading filter: his concordance drops every token any transcriber read as
unclear, and splits at every space any transcriber saw. Odd tokens leave, so the regular share rises. A single
transcription keeps those tokens and would score lower. Both outcomes are possible here, and either moves the shares.

## What favors the hypothesis over the alternative
ZL3b and GC land within 5 points of the published shares although neither has the concordance filter.
What would favor the alternative: both land lower, with the gap in unstructured and separable tokens that single
readers keep. The context row (IT2a, Takahashi, the transcriber nearest the concordance's source) shows how far one
reader moves by itself. It is not part of the rule.

## Scope, code and counting rules (read from v4j, not run)
- Alphabet and conversion: `SlotAlphabet.fromEva`. `ckh cfh cth cph` -> `K F T P`; `ch sh` -> `C S`; `eee ee` -> `B E`;
  `iii ii` -> `U J` (in that order). `g v x u j b z '`, a stray `c`, `h` and `?` make the token unreadable.
- A token is readable if every character is one of `o e E B C S y a d i J U k K l r s t T n q p P m f F`.
- Words split at `.`, `,` and plant gaps `<->`. Plant gap = space. Alternative readings take the first, ligature braces
  keep their content, `@nnn;` is unreadable, `<!...>`, `<%>`, `<$>` are removed.
- Decomposition (`internalDecompose`): walk slots 0..11 once, take the first glyph of the slot that starts the
  remaining string, no backtracking. The word is regular if the string is used up. Then glyphs are pushed right
  (affects slot positions only, not the class).
- Separable: not regular, the consumed part and the remainder each longer than 1, and the remainder is regular by the
  same walk. Unstructured: the rest.
- Verified separable: min(count(part1), count(part2)) >= count(word).
- Shares are of readable tokens and of readable types (types as the set of readable token strings).
- Every locus type is used (paragraphs, labels, circles), as in his concordance.

## Controls, run first; if any fails the report says control-failed and ZL3b and GC are not scored
1. Classifier on his own concordance, in his Slot alphabet (`;c` lines). Pass: all six shares within 1 point of
   86.6/10.4/3.0 (tokens) and 51.3/37.1/11.7 (types); the counts printed beside his (27,114; 3,249; 954 tokens and
   2,617; 1,892; 596 types).
2. Converter: my EVA to Slot on the `;c` lines of his EVA file gives the same token multiset as his Slot file.
3. Floor: shuffle the glyph units inside each readable concordance word (seeded, 20 reps). The regular share must fall
   by >= 30 points, so the grammar can reject, and the rule can be falsified.
Pass for the whole set: 1, 2 and 3.

## Rule, fixed now
Per file, baseline = Zattera's published shares. Move = signed difference in points on four numbers: regular tokens,
regular types, separable tokens, separable types. File verdict by its largest absolute move.

| Outcome | Condition |
|---|---|
| Holds | both files, every move <= 5 points |
| Falsified | either file, any move > 10 points |
| Undecided | otherwise |

Per Currier language A and B (`$L` of ZL3b, shared by GC2a) are reported for both files. They are descriptive and not
in the rule. Type shares in small subcorpora run lower than in the whole text; the table lists N so a reader can judge.

## Caveats stated now
- GC2a is in Claston's v101 alphabet. It enters through the EVA table of T442b, learned by alignment to ZL and IT2a,
  so GC is not free of ZL in its spelling. Tokens with an unmapped unit (1.9%) are unreadable and leave, as rare glyphs do
  in the concordance.
- Both files are single readers' work, so their shares include tokens the concordance would drop. That is the
  contrast under test, not a defect.
- Tokenization differences and file size shift type shares independent of the grammar. Anything beyond the rule
  (bootstrap intervals, size matching, restricting to tokens ZL and GC agree on) is exploratory and labeled so.

## Not done here
Step two of the issue (pruned grammar plus edge MI as a generator target) is an open lead.
