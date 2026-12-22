# T847 · Does equal word count align the same glyph spans?

[Issue 450](https://github.com/nmoinvaz/voynich-log/issues/450) at 5d1364c0.
Audit T709's caveat. No earlier agreement or ending statistic is rerun.

| Parent line sample | A | B |
|---|---:|---:|
| T653 retained | 808 | 1,068 |
| T709 counts agree | 850 | 1,110 |

Use T653's ZL page language, T442 tokens and T637 pooled GC conversion.
T709 requires a positive equal count across all three readings. T653 also
requires a readable first slot and at least one readable later slot across
all three. Freeze both key sets. These samples overlap.

Within each sample pair ZL with IT and GC separately. Use the native divisions
of both readings. Require fully readable lowercase a–z words on each side
and equal glyph streams after parsing compounds inside tokens as in T681.
Report losses by unreadable side (including both), then stream difference.
Measure every eligible slot including the first and last. Count lines touched
and slots with different half-open glyph spans at the same index. Report
unequal starts separately. As in T722 partition at all shared cuts. A changed
line with equal token counts in every interval has only shifts. Any interval
with unequal counts implies compensating splits and merges elsewhere on the
line. Count such lines separately, including mixed cases there.

Flag a sample and reading pair if strictly over 1% of slots differ. Any cell
below 500 eligible slots makes the audit untestable. Otherwise any flag refutes
and none supports. No extrapolation to excluded lines.

## Before any cross-reader span comparison

Reproduce both parent sizes by section. Require no mismatch on readable
self-copies of each source. Shuffle synthetic line inventories using Random(847).
Move one cut by one glyph on each selected line, keeping both pieces nonempty.

| Trials | Slots | Moved cuts | Unequal slots | Flag |
|---|---:|---:|---:|---|
| 20 | 1,000 | 5 | 10 | no |
| 20 | 1,000 | 6 | 12 | yes |

Require exact offsets and flags in both reader directions. Check compounds,
balanced splits and merges, unequal counts, unreadable material, different
glyph streams and a deliberate error. Commit passing controls before scoring.
Require byte-identical replay.
