# T943 · Do long e and i runs co-occur on a line?

[Issue 546](https://github.com/nmoinvaz/voynich-log/issues/546), base 649bf0d1.
Use T867's T806 patterns and parser on dl/ivtff ZL3b-n then IT2a-n.
Use each file's own B header, including fRos. Take P lines. Commas,
dots and whitespace separate tokens. Both drawing gaps break segments.
T806 uses the first alternative, drops braces and apostrophes, and keeps
unreadables in the slot count. Exclude the first and last slot of the
whole line. Eligible words must match [a-z]+ after parsing.

Take one pair per line. The E word has one maximal e run and no i. The I
word has one maximal i run and no e. Require the same segment with at
least one intervening token. Maximize slot distance in either order,
breaking ties by earliest E then earliest I. A long run has at least two
glyphs. T854.collapse replaces the i run with a single marker for the
I word's frame.

## Gate

With E flags fixed, exchange long-I flags within page and I frame. Use
T862's exact hypergeometric convolution. Freeze the SHA256 of the UTF-8
repr of sorted ((page, I frame), long E, short E, long I) rows from the
separate-margin pilot.

| Reading | Lines | Groups | Variable | Critical X | SHA256 |
|---|---:|---:|---:|---:|---|
| ZL | 1462 | 794 | 88 | 315 | dce0a624af750f0cabb46d970a630de6995e19900310e8af77934be539245b27 |
| IT | 1481 | 823 | 93 | 324 | f98be7f349ee8312b5f04096555e43ff99adeaec646739b5c87e073d1b3fa3d1 |

Exhaust tiny exchanges. Check both orders, both tie rules, line edges,
intervening unreadables, drawing gaps and multiple runs. Reject a wrong
pair choice. Require exact size ≤ .05 and power ≥ .80 with weights tilted
by 2^X. Use Random(943) once, ZL then IT, 200 null then 200 plant draws
per reading from the cumulative integer weights in increasing X order.
Require ≤16 null calls and ≥160 recoveries per reading. Any miss means
control-failed. Commit the gate before counting observed co-occurrences.

## Decision

X counts lines with both runs long. Supported if the inclusive upper p
is ≤ .05 for both readings, refuted at the gated strength if neither,
undecided if one. Show groups where X can change separately. Fixed groups
provide a constant offset. This measures association conditional on page
and I frame. Other word context, position and dependence within a page
can affect the result.
