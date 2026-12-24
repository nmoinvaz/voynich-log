# T1767 (#1373): joined prefixes and the word junction

Committed before the counted list, any J or any F. Measure only; no decoding.

## Question

Across alphabetic Bible translations, does the junction J rise with the start share F?

## Units and loaders

- Files: `dl/bible/*.xml`, verses read with T402's segment pattern (`<seg id='b.X.n.n'>`).
- Selection: T402's test, run as T402 ran it: not in T392's `SKIP`, T402's tokens (`bible_u`, then `norm`) number at least 40,000, and `alphabetic` holds.
- Counted: the selection minus `Coptic-NT` and `Latin` (seen already) and minus `-tok` files. A `-tok` file is the same translation again (T392 leaves it out; T402 did not).
- Words: the joined verse text is lowercased and NFD-normalized, marks (category M) and format characters (Cf) are deleted, and each run of letters is a word. A diacritic therefore does not split a word. Apostrophes and hyphens are not letters and do split.
- Why not T402's tokenizer for measuring: `bible_u` splits at combining marks, which cuts words inside and makes false junctions. It is reported as a second, non-deciding reading.
- Sentences: split at `.` and at any character whose Unicode name contains `FULL STOP`. Verse ends do not split. In a text with no full stop at all, each verse is a sentence.
- Voynich: T402's loader (`t328_gap_junction.lines`) on `dl/ivtff/ZL3b-n.txt` and `IT2a-n.txt`: paragraph lines of pages with a Currier language, glyphs with ch, sh, cth, ckh, cph, cfh as one unit. A line is a sentence. A and B pooled; A and B also shown apart.

## Statistics

- J: mutual information (bits) between the last letter of a word and the first letter of the next word of the same sentence, over the first 110,000 such pairs (all, if fewer), minus its mean over 20 successive shuffles of the first letters (`random.Random(1767)`, new per text).
- F: over the first 120,000 tokens (all, if fewer). Eligible types have at least 2 tokens and at least 4 letters. F is the share of eligible types whose string without its first 1 or first 2 letters (at least 3 left) is a type, at any count, in the same tokens.
- Statistic: Spearman rho of F and J over the counted languages, average ranks for ties.
- Null: 10,000 permutations of J (`random.Random(1767)`), p = (1 + count of rho_perm >= rho) / 10,001, one-sided upper.

## Gates and controls, in order

1. Counted list and forecast, committed before any J (`gate.md`).
   - Power: 1,000 simulated sets of n = the number of counted languages. Each is n bivariate normal pairs with Pearson r = 2 sin(pi/12) = .5176, which is a rank correlation of .5. A set passes at p < .01 against the permutation null above. Bar: at least 970 pass. Else control-failed, with the correlation that does reach 970.
   - Null rate (negative): the same with r = 0. Bar: at most 20 of 1,000 reach p < .01. With a true rate of .01 the chance of failing by luck is .002.
2. Instrument controls on Latin, which is not counted (`control.md`).
   - N1, negative: shuffle all Latin words, keeping sentence lengths. Bar: |J| <= .005.
   - P1, positive for J: in the N1 text, for each pair with probability .1 set the next word's first letter to the previous word's last letter. Bar: J >= .03.
   - P2, positive for F: give each Latin token, with probability .3, one of the prefixes k, w, y. Bar: F rises by at least .05 over plain Latin.

Any failed bar stops the run as control-failed; the manuscript is then not scored.

## Decision rule

| p | Verdict |
|---|---|
| below .01 | supported |
| .01 to .05 | mixed |
| above .05 | refuted |

A negative rho gives a large p and so refutes. Abstain as undecided if two runs under different `PYTHONHASHSEED` are not byte-identical, or if a counted text fails to load.

## Reported, not deciding

- J without the pairs that touch the 30 commonest words of the first 120,000 tokens, and its rho with F.
- The end share (last 1 or 2 letters removed), and its rho with J.
- ZL3b and IT2a on J and F, with their places among the counted languages.
- Languages whose J exceeds the Voynich's (ZL3b and IT2a, pooled), listed.
- rho and p with T402's tokenizer, and with `Vietnamese-tok` added back.
- Coptic-NT and Latin values.

## Limits known now

- Related languages are not independent, and the permutation treats them as if they were.
- F grows with vocabulary size, so short texts may read low.
- Where an apostrophe writes a sound, splitting there cuts words.
