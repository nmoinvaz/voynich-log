# T460: the h2/H1 gate in two alphabets (issue #76)

Source: Lindemann & Bowern, arXiv 2010.14697.

## Correction to the issue text (made before any scoring)
IT2a is a second EVA transcription, not a second alphabet. The two alphabets used are EVA single
characters and EVA glyph tokens (`cth|ckh|cph|cfh|ch|sh|[a-z]`). GC2a (v101) is a third reading
of the manuscript, used only to measure the alphabet spread.

## Hypothesis
A scribe who builds Voynich words from fixed pieces writes text whose next glyph is nearly fixed by
the last one (low h2) while single-glyph frequencies stay ordinary (H1).

## Rule (fixed)
h2 and H1 as in `scripts/gates.py` (space symbol between words and at line ends). A candidate
written in EVA passes only if h2 is within .15 bit of the Voynich ZL value in both alphabets, at
equal token count (first n tokens of each). H1 is reported, not gated.

## Controls (run first)
- plain Latin (letters) must fail;
- Naibbe must pass.
If either fails, the gate is miscalibrated: no further candidate gets a verdict.

## Known beforehand
The paper gives h2 for its own Naibbe ciphertext (2.34 in raw EVA), and `gates.py` gives ZL
paragraphs 2.107 (single) and 2.234 (glyph tokens). The rule was set in the issue, not tuned here.

## Abstaining
Candidates not written in EVA get no verdict.
