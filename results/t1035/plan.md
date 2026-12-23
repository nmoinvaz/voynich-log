# T1035 · Recount the division of label words

[Assignment](https://github.com/nmoinvaz/voynich-log/issues/638) ·
[Original rule](https://github.com/nmoinvaz/voynich-log/issues/443) ·
[Plan](../t840/plan.md) · [Published counts](../t840/README.md)

The hypothesis is exact reproduction of the following numbers. The unit is the
exact page identifier and integer L locus. Count eligible words, ZL minus IT2a.

| Check | Target |
|---|---:|
| ZL3b-n eligible words | 1,072 |
| IT2a-n eligible words | 945 |
| Identical nonempty readable keys | 645 |
| Missing or duplicate | +156 |
| Empty or unreadable | −8 |
| Different readable letters | −5 |
| Identical readable letters (D) | −16 |

Supported if every target matches, refuted on any miss, undecided if a check
cannot run. Reconcile to the independent word totals. Show key counts, gross
gains, the raw and length effects, the comma exclusion and extra locators
as diagnostics. The original division claim needs D at least +64.

## Method

Use the two normalized IVTFF files as data. Write a fresh standard library
parser. No original imports, execution or derived inventories. T1017 previously
exposed me to the separator handling. Record conventions missing from the
written sources as plan defects. After freezing the toy, check only those
conventions against the reviewed source and disclose any difference.

Take L locators except the two exclusions documented in the plan. Count each
exclusion before filtering and admit both only in the sensitivity. Remove
inline comments, take first alternatives, split at drawing breaks, dots and
commas, strip other tags and brace delimiters. Keep every nonempty piece for
comparison. Count lowercase ASCII pieces of two or more glyphs. Working
convention for T409 glyphs is longest match of cth, ckh, cph, cfh, ch, sh,
then single letters. Working drawing separator is <code>&lt;-&gt;</code>.
Check the tilde convention explicitly.

Give duplicates priority over missing, summing all admitted words. For each
shared single record concatenate raw pieces before filtering, then classify
empty or unreadable, different or identical. Sum signed differences within
each class. Reverse readers and require the inverse differences.

## Gate

Commit before reading any real count. Use a hand-built toy with different
pages at one number, integer-equivalent identifiers, all classes, duplicates,
filter losses, both excluded locators and a non-label. Require exact per-key
counts, nets, coverage, reversal, self-copy and order invariance. A mutation
joins a comma and must fail. Stop if the toy fails. Run the recount twice,
comparing every generated file byte for byte.
