# T1805 plan: aligning a named pharmacopoeia to the recipe section (build and forecast)

Written before any alignment score was computed. No manuscript paragraph is aligned to a book in this task.

## What is read from the manuscript

ZL3b, $I=S paragraphs as T889 takes them (292; the loader is copied from scripts/t889_order.py). Only the layout:
the page order, the paragraphs on each page, and the pooled set of paragraph word counts. The order of the word counts
is discarded; heads are never read. IT2a is left to the follow-on.

## Books

`entries_antidotarium.csv` (138 entries) and `entries_circa.csv` (205 chapters): title, initial letter, word count.
See SOURCES.md. The head of a planted entry is its first word.

## Planted section

1. Layout: the section's pages with four lost pages put back between f108v and f111r (the missing f109-f110 sheet),
   each with a paragraph count drawn from the quire's pages. T slots in all.
2. The copy keeps round(k n) of the book's n entries at random, in order, k = 1, .75, .5. It fills consecutive slots
   from a random start. Other slots are fillers.
3. A kept entry's length is max(1, round(w M/m exp(s N))) words: w the entry's count, M the section's median paragraph,
   m the book's median entry, N standard normal, s = .3 or .6 (unevenness of the abridging).
4. A kept entry's head is the first Naibbe word of its first title word; a filler's is that of a random Latin word
   from T889's pool. A filler's length is drawn from the section's word counts. The head unit is T889's 2-unit key.
5. The four lost pages are removed, leaving 292 paragraphs.

## Alignment score

A monotone one-to-one matching of entries to paragraphs; skipping either side is free. A match scores b + l + h.

- l: the log likelihood ratio of a bivariate normal with correlation r against independence, at the normal scores of the
  entry's length (within the book) and the paragraph's (within the section).
- h: ln P(key | initial) / q(key), q the key's share of the paragraphs, P = (c + a q) / (C + a) from the matched counts.
- c is learned by three rounds of matching and recounting. Nine starts: the copy taken as spanning n, .75 n or .5 n
  paragraphs, at the start, middle or end of the section. The score is the best final total.

r, a and b are chosen on seeds 0-7 from r in {.5, .8}, a in {5, 20}, b in {0, .5}: the setting with the largest mean
z of the plant's score against 49 nulls, over both books at k = .75, s = .3. Dev seeds are not reused.

## Null and "found"

The null is the same book with its letter blocks (runs of one initial) permuted as wholes, entries intact, scored by
the same search. p = (1 + nulls scoring at least as high) / 100 with 99 permutations; a trial stops at its 5th such
null, since p is then above .05. Found means p <= .01 (the bar); p <= .05 is also reported.

## Arms (each book, 20 seeds 100-119)

| arm | role |
|---|---|
| clean: k 1, s 0, no lost sheet | positive control: found in at least 18 of 20 |
| fillers only, no book | negative control: found in at most 1 of 20 |
| k 1, .75, .5 by s .3, .6 | forecast |
| drifting head habit .67 .5 and .9 .5 (as scripts/t1797_graded.py), drawn lengths, same layout | competitor |

Reported per arm: found at .01 and .05, and the share of kept, surviving entries matched to their own paragraph.

## Reading

A build: no verdict on the manuscript. A level is usable by a follow-on if at least 16 of 20 plants are found at .01
and each competitor arm and the fillers arm in at most 1 of 20. If the positive control fails, that is reported first
as control-failed; the forecast arms still run, since they read planted text only. If a competitor is found in more
than 1 of 20, the follow-on cannot take "found" as evidence for the book at that bar.

## Checks

The whole run is repeated under another PYTHONHASHSEED and the outputs compared byte for byte.
