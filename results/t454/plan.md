# T454 plan: one sign per common word, Tironian style (fixed before scoring)

## Scribe's process
The scribe copies Latin. For each of the commonest words he writes one memorised sign, as with the
Tironian *et*. The sign stands where the word stood, so the commonest Voynich words should keep the
neighbours that the commonest abbreviated-Latin words keep: who comes just before and just after.

## Data
- Source: the top 30 word types of ZL3b paragraph text, Currier A and B separately. Neighbours are
  counted inside a line only.
- Reference: the whole Latin Bible and the whole of Pliny, heavily abbreviated
  (`t448.abbreviate(w, True)`), cut into lines with the line lengths of the Voynich language compared.
  Each has its own top 30.

## Profiles and matching
- Over the top 30, c[i][j] counts word j right after word i (window of one). Expected
  e[i][j] = row[i] col[j] / total. Cell R = (c - e) / sqrt(e + 1), which removes plain frequency.
- A word's profile is its row of R (after) and its column (before), 60 numbers. The similarity of a
  matched pair is the cosine of the two profiles with neighbour identities mapped through the matching.
  The score S is the mean over the 30 pairs.
- The matching maximises sum(cosine) - 0.5 |ln f_source - ln f_reference| (f = share of all tokens), by
  best pair swaps from 10 starts (frequency-rank order and 9 random).

## Nulls
1. S of 1,000 random matchings (the issue's null).
2. The same optimised S on 300 copies of the source with words shuffled within each line.

An optimised matching beats random matchings by construction, on any text. So null 1 alone cannot
decide: a text **beats** a reference only if S is above 99% of null 1 **and** above 99% of null 2.

## Positive controls (first), at A size and at B size
- **(a)** A stretch of the Latin Bible not used in its reference, words relabeled by a random code,
  matched to the reference: at least 50% of its top 30 recovered.
- **(b)** The same number of words of the Italian Bible against the Latin Bible reference: beats it.

Any failure at either size: **control-failed**, and the Voynich is not scored.

Descriptive: recovery in (a) with a 200,000-word stretch; Timm's generated text against both
references (a text with no message, as a check on what a pass would mean).

## Verdict rule
- **Favored** if A and B each beat both Latin references.
- **Refuted** if S is under 95% of null 2 for both references in both A and B.
- Otherwise **undecided**.

If favored, the matched pairs are listed as exploratory. No reading is claimed.
