# T781 plan: do the quire 20 margin stars classify their paragraphs?

Committed with the gate. No statistic has joined a real star class to the text. The star comments and their order were read.

## Change to the filed counts

The filed points units were 221 paragraphs (130 seven, 91 eight). The parser behind them forced 7 ambiguous comments into a class. The coordinator ruled to drop them, so the points units are **214 paragraphs: 128 seven, 86 eight**.

| First line | ZL comment | Had been counted as |
|---|---|---|
| f107r.45 | Light star, 7/8 points, tail | eight |
| f114r.39 | Light star, 7/8 points, tail | eight |
| f114v.14 | Light star, 7/8 points, tail | eight |
| f115r.10 | Light star, 7/8 points, tail | eight |
| f106r.36 | Light star, dotted, 9/8 points, tail | eight |
| f112r.27 | Light star, dotted, 8/7 points, tail | seven |
| f114r.4 | Light star, 6/7 points, tail | seven |

Another 12 comments (6, 9, `7?`, `8?` or `[9|8]` points) were in neither class before or now. The dot units do not change.

## Units

Paragraphs of quire T text pages (hand 3, B), each with ZL's star comment above it. f108v, f111r, f111v and f116r are dropped, then each page's first paragraph.

| Comparison | Paragraphs | Pages | Classes |
|---|---:|---:|---|
| points | 214 | 18 with both | 128 seven, 86 eight |
| dot | 191 | 16 with 40% or more dotted | dotted or not, dark stars left out |

Words: `[a:b]` reads as `a`; braces, apostrophes, `@n;` codes and comments are removed; `.`, `,` and drawing gaps split words; words with `?` are dropped.

IT2a gives the text of the same loci, under ZL's star classes.

## Statistic and nulls

- Feature sets: word types used 10+ times, and glyph bigrams with word edges used 20+ times, both counted over the comparison's own paragraphs.
- Residual: a paragraph's count minus its length in words times its page's share. Shares come from the comparison's own paragraphs.
- Statistic: each feature's residual total over one class, squared, divided by its within-page permutation variance, summed over features.
- Nulls: points classes shuffled within each page; dot classes kept or swapped by page. 10,000 draws, `Random(781)`.
- Four tests (two comparisons, two sets), alpha .0125 each.

## Gate

20 random labellings per comparison, on ZL. Points keep each page's class counts. Dot classes alternate, swapped at random by page.

- Vocabulary plant: in one class, each word becomes one of 5 types (used 10 to 60 times) at odds of 5%. The word test must find it 16 times in 20.
- Glyph plant: in one class, each `o` word gets a `q` prefix at odds of 40%. The bigram test must find it 16 times in 20.
- No plant: each test calls at most 2 times in 20.

| Comparison | Plant | Word test | Bigram test |
|---|---|---:|---:|
| points | none | 0 | 0 |
| points | vocabulary | **19** | 4 |
| points | glyph | 11 | **17** |
| dot | none | 0 | 1 |
| dot | vocabulary | **20** | 8 |
| dot | glyph | 18 | **20** |

**Passed.** A second run wrote the same file.

## Verdict rule

- Supported: a ZL p <= .0125 and the same test p <= .05 on IT2a.
- Refuted: no ZL p <= .0125.
- Otherwise undecided.

A refutation covers class effects of the planted sizes only.
