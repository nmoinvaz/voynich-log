# T1769 (#1375): word starts on shared stems, against chance

Committed before any value from a corpus. Measure only; no decoding.

## Question

Does the Voynich have a larger excess of start families over chance than any alphabetic Bible language?

## Change to the issue's positive control

The issue joins one prefix to each Latin word type, fixed per type. That cannot pass. It leaves no bare stem in the
text, and F counts a word only when its stripped form is a word too. On made-up words F fell from .502 to .000.

The coordinator approved this replacement before any corpus value: each Latin token is left bare or takes p, t, n, pa
or ta, 1/6 each, seed 1769. The bar is unchanged.

## Units and loaders

- Bible files: `dl/bible/*.xml`, verses read with T402's segment pattern (`<seg id='b.X.n.n'>`).
- Selection, as T402 ran it: not in T392's `SKIP`, T402's tokens (`bible_u`, then T392's `norm`) number at least 40,000,
  and `alphabetic` holds.
- Counted: the selection minus `Coptic-NT` and `Latin` (seen already) and minus `-tok` files (the same translation again).
- Words, as T1767: the joined verse text is lowercased and NFD-normalized, marks (category M) and format characters (Cf)
  are deleted, each run of letters is a word, and `norm` is applied. Sentences split at full stops. Sentence breaks do
  not change the token order, so they do not change any share here.
- Voynich: T402's loader (`t328_gap_junction.lines`) on `dl/ivtff/ZL3b-n.txt` and `IT2a-n.txt`: paragraph lines of pages
  with a Currier language, A and B pooled, in file order. ch, sh, cth, ckh, cph and cfh are one letter each. The loader
  drops words with uncertain characters.
- Cut: the first 30,000 tokens of each text. A Voynich transcription with fewer is used whole and said so.

## Statistics

- F (start share), as T1767: eligible types have at least 2 tokens and at least 4 letters. F is the share of eligible
  types whose string without its first 1 or first 2 letters (at least 3 left) is a type, at any count, in the same text.
- G (end share): the same with the last 1 or 2 letters removed.
- Surrogates: 20 per text from one `random.Random(1769)`, new for each text. Each word type, in order of first occurrence,
  becomes a random string of its own length. Letters are drawn independently from the text's token-weighted letter
  frequencies. A string of 3 or more letters already given to an earlier type is redrawn, so those types stay distinct
  and keep their token counts. Types of 1 or 2 letters cannot be eligible or be a stem, so they are not checked.
- Excess: E_start = F minus the mean F of the surrogates. E_end = G minus the mean G of the same surrogates.

## Gates and controls, in order

1. Counted list and power forecast, from counts alone, committed before any E (`gate.md`). Bar: at least 60 counted
   languages with 30,000 tokens. Else control-failed.
2. Controls (`control.md`), committed before the manuscript is scored.
   - Positive: Latin with the plant above, its letter frequencies taken from the planted text. Bar: its E_start is above
     the E_start of every counted language, unmodified.
   - Negative: one random-string surrogate of Latin (`random.Random(1770)`), scored as a text of its own. Bar:
     |E_start| <= .02.

Any failed bar stops the run as control-failed; the manuscript is then not scored.

The gate reads Voynich token counts only. The control step computes E for Latin and the counted languages, since the
positive bar needs them.

## Decision rule

| Outcome | Verdict |
|---|---|
| E_start of ZL3b and of IT2a both exceed the largest counted language's | supported |
| at least 5 counted languages exceed both | refuted |
| otherwise | mixed |

Comparisons are strict. Abstain as undecided if two runs under different `PYTHONHASHSEED` are not byte-identical, or if
a counted text fails to load.

## Reported, not deciding

- E_end, and E_start minus E_end.
- Coptic-NT and Latin beside the counted languages.

## Limits known now

- F asks the stripped string to be a type. Two words that share a stem with different starts, neither bare, do not count.
- Related languages are not independent.
- F rises with vocabulary size. The surrogates keep the type count, which offsets only the chance part of that.
- Where an apostrophe writes a sound, splitting there cuts words.
