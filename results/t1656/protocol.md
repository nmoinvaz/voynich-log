# T1656 · Counts-only forecast protocol

Base 0e8157d4, issue #1259. This fixes the choices before listing
twins or counting spaces. The plan will include the forecast result.

Reuse T1652's paragraph loader and interior type counts. Take ch and
sh with identical suffix and at least 30 interior occurrences each.
Freeze each reading separately. Do not join any following word to a
twin. For the synthetic baseline use the q-initial fraction of all
interior tokens in that reading, computed from the histogram alone.

After committing the lists, count only line, Currier language, twin,
form and separator. Use @ and + paragraph lines with at least four
kept words. Include line starts. Require immediately adjacent kept
slots with a dot or comma between them. Skip drawing gaps and
unreadable slots. Keep zero-outcome information out of this count
as well as positive outcomes. Never inspect the next word's spelling.

Pool tokens over twins as in T1652. For each boundary class take
the share of q after sh minus the share after ch. Subtract the dot
gap from the comma gap. Resample contributing lines with replacement
1000 times with seed 1656. Use the 25th smallest and largest
contrasts. A missing denominator makes a copy fail.

For ZL3b simulate 1000 copies from the marginal rate alone. Preserve
each contributing line's slots and marks. Shuffle labels within twin.
Independently generate synthetic q flags at the marginal rate.
Among comma sh tokens set enough zero flags to one, by independent
flips with probability .10 divided by the fraction of zeros there,
to add .10 in expectation. If there is insufficient capacity the
copy fails. No other cell changes. Use seeds 1656:forecast:k with
zero-based k. The forecast is the fraction with intervals wholly
above or wholly below zero. Below .95 stop as control-failed.
The marginal rate models a baseline. It cannot measure the actual
conditional q rate. Even a perfect synthetic recovery would still
require the positive control.
