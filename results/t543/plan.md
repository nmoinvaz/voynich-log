# T543 plan: T533's scribe on Italian and on Pliny's herbal books, each with its own reader model

Written and committed before any T543 text was made or scored. Issue #159.
Not a blind design: T536 (F611) saw the reader pass on Italian and on Pliny from book 20 with a held-out Pliny model.

## Hypothesis (the scribe's process)

T533's fit does not depend on the Latin Bible. The same scribe, with the same desk (chart, habit card, quire tables,
modifier, fusion, last five words in view), copying another work gives the same traits. Nothing is fitted.

## Rule (from the issue)

Misses are of the 12 T448 traits, median over the five seeds, per plaintext and section.
- Favored: both plaintexts have median B misses <= 2 and median A misses <= 3.
- Refuted: either plaintext has median B misses >= 5.
- Otherwise undecided.

## Controls (first)

1. T533's Latin Bible seed 600, B and A, reproduced byte for byte (lines and layout).
2. T518's own controls (for its slot shares).
3. The reader recovers at least 99% on every text (20 texts), with no spelling shared between letters and no
   entry's edge glyph changed.

A failed control: control-failed, and nothing is scored.

## Settings

As T533: r .05 edge-keeping quire revisions, card habit h .4, B q .70, m .25, s 2, f .06, A q .50, m .25, s 0,
f .06. Seeds 650-654, A and B. T536's code is imported, not edited.

## Plaintexts and reader models

| Plaintext | Letters enciphered | Reader's letter model |
|---|---|---|
| Italian Bible | the first 56,000, from word 0 | Italian Bible from word 20,000 on (as T536) |
| Pliny from book 20 | the first 56,000 from the start of book 20 | Pliny held out: books 1-19 and 26 on |

The 56,000 letters end in **book 20, chapter 17, section 191**, inside `parturientibus` ("item vulvarum dolori
deditque bibendum cum aneto partu|rientibus"). Book 20 holds 78,776 letters, so the text does not reach book 21,
and the held-out boundary (26 on) stays. Books 21-25 are in neither the plaintext nor the model.

Books 1-19 include book 1's contents lists, which name the topics of every later book, book 20 included. These are
headings, not the running text. They stay in the model, as the issue fixes books 1-19.

Both works go through `vx.bible`-style word cutting and the cipher's `clean_line`. The model's words are filtered to
a-z first (Greek dropped), as the plaintext's are.

## Reported, deciding nothing

Per plaintext, section and seed: the 12 T448 traits, `gates.py` measures, split share, T518 slot shares, drift,
near-repeats, reader accuracy. Seed 650's texts are saved. One graph of misses per seed beside T533's Latin Bible
(T533 ran on seeds 600-604).

## Abstaining and labels

No seed is replaced or added. Anything chosen after seeing results is labeled exploratory.
`PYTHONHASHSEED=0`, `python3 -P -s -B`, 2 processes, `nice -n 10`.
