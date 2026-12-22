# T760 plan · Does a paragraph's first gallows follow the previous one's?

Issue [#363](https://github.com/nmoinvaz/voynich-log/issues/363). Manuscript
statistics only. No observed same-class share has been computed.

## Data

ZL3b-n primary, IT2a-n beside. Currier A and B (`$L`) separately. Paragraph
text loci only. A paragraph starts at a `<%>` mark and its head is the first
word of that line. Consecutive means consecutive marked paragraphs on one
page (one side or foldout panel). Lines with no mark start nothing.

Paragraphs are split with T418a's `paragraphs`. T328's line loader is not
used: it drops any word holding a rare-glyph code, so the second word would
stand in for the first.

## Classes

The first glyph of the head word, taking the first of bracketed readings.

| Class | Glyphs |
|---|---|
| p, t, k, f | the plain gallows |
| G (other gallows) | bench gallows cph, cth, ckh, cfh; ZL's rare codes 132, 133, 156, 159, 176, 177, 180, 181, 183, 199, 216 |
| N (non-gallows) | everything else, with code 155 (IT2a reads sh) |

T658 files a bench gallows under its gallows. Here the issue lists "other
gallows" as its own class, so bench gallows go there. A head IT2a marks
`?` has no class: it joins no pair and its neighbors are not bridged.

## Statistic

O is the count of consecutive pairs with the same class. E is its exact
expectation when a page's heads are exchanged among its paragraphs. The
p value is two-sided from 10,000 exchanges. The interval is the central 95%
of O/E over 2,000 draws of whole pages with replacement. Both use
Random(760). Pages with no pair add nothing.

## Gate

Per reading and language. Draw each page's arrangement with weight λ to the
number of same-class pairs, with λ set so that expected O over all pages is
1.3 E. This keeps every page's heads. 20 copies, Random(7601). A copy is
detected if O/E > 1 and p < .05. Fewer than 16 detections is untestable.

## Gate, amended before any observed count

An exchange within a page can reach only so many same-class pairs. If 1.3 E
is above that ceiling the plant cannot be made, and the group is untestable.
ZL A's ceiling is 1.29 E: 50 of its 82 pages with a pair have two
paragraphs, where the exchange changes nothing.

As a check, the gate also runs on only the pages where the exchange can
change the count. There 1.3 can be planted in ZL A, and it is detected 7
times in 20. ZL A is untestable either way. The statistic keeps all pages,
as the issue fixes it.

An untestable group's numbers are still listed, as description with no call.

## Decision

Per language, from ZL, in this order.

1. Untestable if ZL's gate fails.
2. Match if O/E > 1 and p < .05.
3. Avoid if O/E < 1 and p < .05.
4. Independent if the interval lies within .8 to 1.25.
5. Else mixed.

IT2a's call by the same rule is beside and cannot change ZL's.

## Beside

- The 6 by 6 transition table with O, E and O/E.
- Recto and verso pages.
- The page's first head against the rest: the first-to-second pair under the
  page exchange, and pairs from the second paragraph on with heads exchanged
  among those paragraphs only. Class shares of first and later heads.

## Known limit

The exchange treats a page's first head like the others. F440 says page
heads carry more p and f. If so, a position effect can move O/E without any
glance at the previous head. The later-heads row is free of it.
