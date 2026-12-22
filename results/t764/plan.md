# T764 · Which joins move the label comparison?

[Issue 367](https://github.com/nmoinvaz/voynich-log/issues/367). Exploratory.
ZL3b-n decides. Repeat the same comparison separately on GC2a-n as
mapped by T646. The original and full-join results are already known.

Use T409's own locus matcher. Running text includes P, R and C.
Labels are L. Use the T757/T734 join operation on the chosen loci.
Keep dots, drawing markers, locator punctuation and markup intact.
Leave all other loci unchanged in the single-group variants.
For the full join apply the operation to the complete file as before.

| Variant | Running text | Labels |
|---|---|---|
| Original | as read | as read |
| Text only | join | as read |
| Labels only | as read | join |
| Full | join | join |

Require synthetic edits to preserve comments, chains and the other group.
Compare ordered T409 words and pages in each partial variant with their
appropriate original and full counterparts. Reproduce the archived
original and full T409 outputs for both readings before scoring partial
variants. Stop on any mismatch. Keep deliberate failures runnable.

Run the unchanged T409 script through the same T646 child used by T757.
Read only its ZL slot, including when GC is substituted there. Keep
its minimum of two glyphs, closer set, matching pools, seed and draws.

| Setting | Value |
|---|---|
| Minimum illustration pool before language fallback | 300 |
| Seed | 409 |
| Draws | 2,000 |
| Central interval | 99% |

T646 row 10c replicates inside the interval including endpoints. Either
direction outside contradicts. Decide from T409's unrounded comparison.
If only the text join reproduces the contradiction call it running-text
driven. If only the label join does, call it label driven. Otherwise
call it mixed. Also report word and closer counts in each group and
comma counts. Matched shares can change with the set of labels sampled.
