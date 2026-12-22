# T852 · Stability of the GC2a transcription across quires

[Issue 455](https://github.com/nmoinvaz/voynich-log/issues/455) at f4c36afc.
Audit the conversion of GC2a v101 transcription symbols to EVA. No scoring
against reference readings and no rerun of earlier manuscript tests.

Use unedited T442b's native P inventory and pair extraction on the T442
cache. Use T786 pages.csv ref_Q for every panel in all files. Untagged
tokens are coverage only. Retain all aligned training pairs in original
order, ZL then IT2a. Recover the original Random(4420) sample by index,
then shuffle the unused ascending indices with the same generator. For
each tagged quire remove its panels in both sources from that priority
list. Refill to the original cap or exhaustion. Freeze the selections by
index digest. Require no held-out index and reproducible original table.

Render each tagged native word twice with T442b, using the archived pooled
table and its own quire's omitted fit. Compare whole lowercase a–z strings.
All unreadable words share one state. Count changed readable spellings,
losses and gains. Give original unreadable totals and quire rows beside.
Supported at most 1% changed among all tagged occurrences, refuted above
1%. Use integer comparison and retain every native token position.

## Gate before any held-out rendering

Reproduce the exact pooled GC table and original inventory. Self-render
must change nothing. Check a synthetic quire-only symbol falls back to
unreadable while a shared symbol stays readable. Check exclusions on both
references including any unused training rows, and a deliberate error.

| Fixture | Shuffles | Slots | Changed | Call |
|---|---:|---:|---:|---|
| At limit | 20 | 1,000 | 10 | supported |
| Over limit | 20 | 1,000 | 11 | refuted |

Random(852) shuffles the fixtures. Require exact offsets, categories,
rates, reversal and decisions. Failure stops as control-failed. Commit
gate before refitting real folds. Save each quire separately. Require
byte-identical replay of all tables.
