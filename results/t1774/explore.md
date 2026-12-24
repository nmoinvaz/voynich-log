# T1774 exploratory check: does the word space carry memory like a glyph?

**Exploratory.** Run by the coordinator on 2026-12-24 before T1774 was filed. The Voynich values
below were seen before any rule was written. They set the task's targets and decide nothing.

Command, from the ledger root:

```sh
python3 -B scripts/t1774_explore.py "$PWD" dl/timm_gen/repo/executable/generate/generated_text.txt <naibbe_ciphertext.txt>
```

The Naibbe text is `voynich_20261028/controls/generated/naibbe_ciphertext.txt` in the archive checkout.

## Statistic

* Units as T1768's loader: paragraph lines of ZL3b and IT2a, `ch sh cth ckh cph cfh` one glyph,
  words within one line. Languages: the Bible texts, cut into lines of 9 words.
* U_space: mutual information between a word's last glyph and the next word's first glyph, minus
  the same with the first glyphs shuffled, over the entropy of the first glyph. 1,500 pairs drawn
  40 times, mean.
* U_g: the same for x and y on either side of an in-word glyph g (x g y inside one word), for every
  g with at least 1,500 such triples.
* "Glyphs below the space": how many U_g fall below U_space.
* Word-length cv: SD over mean of word lengths, in glyphs.

## Values

| text | U_space | glyphs below the space | median glyph U | word-length cv |
|---|---:|---|---:|---:|
| Voynich ZL A | 0.040 | 2 of 6 | 0.096 | 0.39 |
| Voynich ZL B | 0.078 | 6 of 9 | 0.055 | 0.35 |
| Voynich IT A | 0.032 | 2 of 6 | 0.096 | 0.37 |
| Voynich IT B | 0.074 | 5 of 9 | 0.056 | 0.33 |
| Latin | 0.006 | 0 of 21 | 0.175 | 0.51 |
| Latin, e as space | 0.110 | 7 of 20 | 0.129 | 0.89 |
| Latin, spaces at random | 0.103 | 9 of 21 | 0.117 | 0.90 |
| Italian | 0.015 | 1 of 21 | 0.173 | 0.57 |
| German | 0.010 | 0 of 24 | 0.245 | 0.47 |
| Malagasy | 0.057 | 2 of 21 | 0.134 | 0.58 |
| Barasana-NT | 0.036 | 0 of 18 | 0.219 | 0.59 |
| Dinka-NT | 0.027 | 0 of 21 | 0.259 | 0.50 |
| Maori | 0.021 | 1 of 14 | 0.144 | 0.65 |
| Shona | 0.006 | 0 of 23 | 0.167 | 0.39 |
| Vietnamese | 0.011 | 2 of 12 | 0.270 | 0.32 |
| Coptic-NT | 0.036 | 1 of 28 | 0.240 | 0.49 |
| Finnish | 0.004 | 0 of 21 | 0.181 | 0.48 |
| Turkish | 0.006 | 0 of 23 | 0.244 | 0.44 |
| Tagalog | 0.058 | 1 of 21 | 0.181 | 0.61 |
| Timm generator | 0.005 | 0 of 5 | 0.155 | 0.33 |
| Naibbe cipher | 0.001 | 0 of 9 | 0.084 | 0.31 |

## Reading

* In all 13 languages and both generators, memory dies at the space: it ranks below all, or all but
  one or two, of the letters. In the Voynich it ranks among its glyphs (2–6 of 6–9).
* Part of that is the Voynich's own glyphs: memory through an in-word glyph is low (median .055 to
  .096 against .13 to .27 in the languages). Currier B's space also carries more memory than any
  language's (.074 to .078 against at most .058); A's does not (.032 to .040).
* A space that stood for a plaintext letter would cut words at any length (Latin with e as space,
  cv .89). Voynich words are more uniform than any language's here except Vietnamese and Shona
  (cv .33 to .39). So the space looks placed by a rule, not like a letter, while the chain of glyphs
  runs across it.
* Ranks are coarse: only 6 glyphs in A and 9 in B reach 1,500 triples. With seed 1 ZL A read 3 of 6.

## Are Voynich words whole words? (exploratory)

Run by the coordinator on 2026-12-24 after the user asked whether the spaces cut units smaller than plaintext words. `python3 -B scripts/t1774_explore_units.py "$PWD" Latin,Italian`. Latin and Italian are cut by a rough rule-based syllabifier; a word half is the first or second half of its syllables. The link is the mutual information between neighboring tokens in a 9-word line, minus its mean over 5 shuffles. 11,000 tokens each.

| text and cut | tokens | types | one-off types | link to neighbor, bits |
|---|---:|---:|---:|---:|
| Voynich ZL A | 11000 | 3169 | 69% | 0.10 |
| Voynich ZL B | 11000 | 2529 | 68% | 0.17 |
| Latin, words | 11000 | 2851 | 61% | 0.35 |
| Latin, word halves | 11000 | 1816 | 50% | 1.17 |
| Latin, syllables | 11000 | 801 | 30% | 1.46 |
| Latin, two words joined | 11000 | 8517 | 88% | 0.02 |
| Italian, words | 11000 | 1936 | 54% | 0.73 |
| Italian, word halves | 11000 | 1312 | 46% | 1.49 |
| Italian, syllables | 11000 | 590 | 26% | 1.55 |
| Italian, two words joined | 11000 | 6974 | 81% | 0.06 |

Voynich words sit between whole words and two words joined, far from halves or syllables. A homophonic layer (several spellings per word) would push whole words the same way: more types, more one-offs, a weaker link.
