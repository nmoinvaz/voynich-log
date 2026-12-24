# T1772 (#1378): start families against a baseline that keeps letter order

Committed before any E2 value. Measure only; no decoding.

## Question

T1769 found a larger excess of start families in the Voynich than in any counted Bible language. Its surrogates drew
letters independently. Does the excess stay above every language when the surrogates keep each text's letter order?

## Kept from T1769, unchanged

`scripts/t1772.py` imports `scripts/t1769.py` and uses its functions.

- Bible files `dl/bible/*.xml` and T402's selection and tokenizer. ZL3b and IT2a paragraph text from
  `dl/ivtff/ZL3b-n.txt` and `IT2a-n.txt`, pages with a Currier language, A and B pooled.
- Counted languages: the selection minus `Coptic-NT`, `Latin` and `-tok` files.
- Cut: the first 30,000 tokens.
- F (start share) and G (end share). Eligible types have at least 2 tokens and at least 4 letters. F is the share of
  eligible types that are still a type with the first 1 or 2 letters cut off (at least 3 left). G cuts from the end.
- 20 surrogates per text. Types are replaced in order of first occurrence. A string of 3 or more letters already given to
  an earlier type is redrawn.

F, G, token, type and eligible counts use no surrogate, so they must equal T1769's for every text. The script stops if
one differs.

## The new surrogate

- First-order letter chain of the text itself: a start state, then letter-to-letter transitions and an end state.
  Transitions are counted over tokens, as T1769 weighted its letter frequencies.
- Each type gets a string of its own length. A walk from the start is redrawn until it ends at exactly that length.
- Seed: one `random.Random(1772)` per text and chain order.
- Excess: E2_start = F minus the mean F of the surrogates. E2_end = G minus the mean G.

Choices the issue leaves open:

- After 1,000 walks of the wrong length, one walk is drawn with the end state removed and cut at the length. It restarts
  if it reaches a letter that only ends words. This is the "truncating" step, and it also covers walks that run short.
- After 1,000 redraws of an already used string, the duplicate is kept and the two types' counts merge.
- Fallbacks, redraws and merges are reported per text.

## Gates and controls, in order

1. Counted list and power forecast, from counts alone, committed before any E2 (`gate.md`). Bar: at least 60 counted
   languages with 30,000 tokens. Else control-failed.
2. Controls (`control.md`), committed before the manuscript is scored.
   - Positive: T1769's planted Latin (each token bare or with p, t, n, pa or ta, 1/6 each, seed 1769), with a chain
     fitted to the planted text. Bar: its E2_start is above the E2_start of every counted language, unmodified.
   - Negative: one first-order chain surrogate of Latin (`random.Random(1773)`), scored as a text of its own, with its
     chain refitted. Bar: |E2_start| <= .02.

Any failed bar stops the run as control-failed; the manuscript is then not scored.

## Decision rule

| Outcome | Verdict |
|---|---|
| E2_start of ZL3b and of IT2a both exceed the largest counted language's | supported |
| at least 5 counted languages exceed both | refuted |
| otherwise | mixed |

Comparisons are strict. Supported means the start families go beyond what first-order glyph order gives. Refuted means
glyph order explains the excess over languages.

Abstain as undecided if two runs under `PYTHONHASHSEED` 0 and 1 are not byte-identical, or if a counted text fails to
load.

## Reported, not deciding

- E2_end, and E2_start minus E2_end.
- The same values with a second-order chain (state: the last two letters).
- Coptic-NT and Latin beside the counted languages.

## Limits known now

- A chain fitted to a text learns part of that text's own prefixing. A frequent start becomes a frequent way for a
  surrogate word to begin. That lowers E2 for real prefixes too, so a fall does not show that glyph order rather than
  word building made the families.
- A second-order chain learns still more and can reproduce many short words outright.
- F asks the stripped string to be a type.
- Related languages are not independent.

## Commands

    sh scripts/t1772_run.sh gate results/t1772 <scratch>/parts
    sh scripts/t1772_run.sh control results/t1772 <scratch>/parts
    sh scripts/t1772_run.sh score results/t1772 <scratch>/parts
    sh scripts/t1772_twice.sh <scratch>

The control step runs as two processes, each with half the texts.
