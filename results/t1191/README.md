# T1191 · Replay of T809

[Issue 794](https://github.com/nmoinvaz/voynich-log/issues/794) · [Plan](plan.md)

**Verdict: supported.** T809's scripts reproduce its result exactly. All 11 CSVs are byte-identical
to `results/t809`, and all 147 compared numbers match. Nothing was patched.

## Files

`replay` is the audit and independent count on today's native files, with the map run on a
c20baecf tree as T809's README states. The last column is the same map on today's ledger
(origin/main at 1ae63034), which does not decide.

| File | Bytes | Replay | Map on today's ledger |
|---|---:|---|---|
| flagged.csv | 360 | identical | identical |
| helper_screens.csv | 214,996 | identical | differs |
| independent.csv | 928 | identical | - |
| inventory.csv | 50,709 | identical | differs |
| loader_flags.csv | 3,596 | identical | identical |
| loader_screens.csv | 147,520 | identical | identical |
| producer_counts.csv | 89,518 | identical | identical |
| scripts.csv | 53,805 | identical | differs |
| slots.csv | 6,231 | identical | - |
| sources.csv | 155 | identical | - |
| units.csv | 95,725 | identical | - |

The three files that differ on today's ledger only gain rows:

| File | T809 rows | Rows today | T809 rows changed or missing |
|---|---:|---:|---:|
| inventory.csv | 894 | 1,266 | 0 |
| helper_screens.csv | 1,096 | 1,254 | 0 |
| scripts.csv | 1,206 | 1,935 | 0 |

## Commands

Run by `scripts/t1191_run.sh`, one process at a time at `nice -n 10` ([log](run.log)).
`OUT=results/t1191/replay`, and `SCRATCH/frozen` is the tree described in the plan.

| Command (`python3.14 -I -B`) | Exit | Seconds |
|---|---:|---:|
| `scripts/t809_independent.py "$REPO" > "$OUT/independent.csv"` | 0 | <1 |
| `scripts/t809_audit.py "$REPO" "$OUT" "$OUT/independent.csv"` | 0 | 6 |
| `SCRATCH/frozen/scripts/t809_map.py "$OUT"` | 0 | 3 |
| `scripts/t809_audit.py "$REPO" SCRATCH/mutant "$OUT/independent.csv" --mutate=barrier` | 1, as required | <1 |
| `scripts/t809_independent.py "$REPO" --mutate=gap` | 1, as required | <1 |
| `scripts/t809_map.py "$OUT/current_map"` (after copying units.csv there) | 0 | 5 |
| `scripts/t1191_compare.py` | 0 | |

Today's-ledger map printed two `SyntaxWarning` lines while parsing later scripts
(`t1141_toggles`, `t990_recount`). Neither is a T809 file.

Replayed files over 100 kB are not committed. Their digests are in
[texts.sha256](replay/texts.sha256). Each equals its `results/t809` copy where the table says
identical.

F902's note also quotes 12,815 pairs for T806's own script. T809 does not compute that number, so
it is not compared.

## Every compared number

From [compare.csv](compare.csv).

| Where | Number | Quoted | Replayed | Match |
|---|---|---:|---:|---|
| README:19 | T328 within lines ZL3b native | 30456 | 30456 | yes |
| README:19 | T328 within lines ZL3b emitted | 30167 | 30167 | yes |
| README:19 | T328 within lines ZL3b false | 164 | 164 | yes |
| README:19 | T328 within lines ZL3b lost | 453 | 453 | yes |
| README:19 | T328 within lines ZL3b blocked by ? | 63 | 63 | yes |
| README:19 | T328 within lines ZL3b false left | 101 | 101 | yes |
| README:20 | T328 within lines IT2a native | 29933 | 29933 | yes |
| README:20 | T328 within lines IT2a emitted | 29855 | 29855 | yes |
| README:20 | T328 within lines IT2a false | 49 | 49 | yes |
| README:20 | T328 within lines IT2a lost | 127 | 127 | yes |
| README:20 | T328 within lines IT2a blocked by ? | 49 | 49 | yes |
| README:20 | T328 within lines IT2a false left | 0 | 0 | yes |
| README:21 | T328 drawing gaps ZL3b native | 736 | 736 | yes |
| README:21 | T328 drawing gaps ZL3b emitted | 732 | 732 | yes |
| README:21 | T328 drawing gaps ZL3b false | 7 | 7 | yes |
| README:21 | T328 drawing gaps ZL3b lost | 11 | 11 | yes |
| README:21 | T328 drawing gaps ZL3b blocked by ? | 3 | 3 | yes |
| README:21 | T328 drawing gaps ZL3b false left | 4 | 4 | yes |
| README:22 | T328 drawing gaps IT2a native | 769 | 769 | yes |
| README:22 | T328 drawing gaps IT2a emitted | 769 | 769 | yes |
| README:22 | T328 drawing gaps IT2a false | 12 | 12 | yes |
| README:22 | T328 drawing gaps IT2a lost | 12 | 12 | yes |
| README:22 | T328 drawing gaps IT2a blocked by ? | 12 | 12 | yes |
| README:22 | T328 drawing gaps IT2a false left | 0 | 0 | yes |
| README:23 | T328 line breaks ZL3b native | 3312 | 3312 | yes |
| README:23 | T328 line breaks ZL3b emitted | 3311 | 3311 | yes |
| README:23 | T328 line breaks ZL3b false | 77 | 77 | yes |
| README:23 | T328 line breaks ZL3b lost | 78 | 78 | yes |
| README:23 | T328 line breaks ZL3b blocked by ? | 23 | 23 | yes |
| README:23 | T328 line breaks ZL3b false left | 54 | 54 | yes |
| README:24 | T328 line breaks IT2a native | 3277 | 3277 | yes |
| README:24 | T328 line breaks IT2a emitted | 3277 | 3277 | yes |
| README:24 | T328 line breaks IT2a false | 15 | 15 | yes |
| README:24 | T328 line breaks IT2a lost | 15 | 15 | yes |
| README:24 | T328 line breaks IT2a blocked by ? | 15 | 15 | yes |
| README:24 | T328 line breaks IT2a false left | 0 | 0 | yes |
| README:25 | T328 break refs on gap pages ZL3b native | 1348 | 1348 | yes |
| README:25 | T328 break refs on gap pages ZL3b emitted | 1348 | 1348 | yes |
| README:25 | T328 break refs on gap pages ZL3b false | 32 | 32 | yes |
| README:25 | T328 break refs on gap pages ZL3b lost | 32 | 32 | yes |
| README:25 | T328 break refs on gap pages ZL3b blocked by ? | 5 | 5 | yes |
| README:25 | T328 break refs on gap pages ZL3b false left | 27 | 27 | yes |
| README:26 | T328 break refs on gap pages IT2a native | 1279 | 1279 | yes |
| README:26 | T328 break refs on gap pages IT2a emitted | 1279 | 1279 | yes |
| README:26 | T328 break refs on gap pages IT2a false | 3 | 3 | yes |
| README:26 | T328 break refs on gap pages IT2a lost | 3 | 3 | yes |
| README:26 | T328 break refs on gap pages IT2a blocked by ? | 3 | 3 | yes |
| README:26 | T328 break refs on gap pages IT2a false left | 0 | 0 | yes |
| README:27 | T790 triples ZL3b native | 17727 | 17727 | yes |
| README:27 | T790 triples ZL3b emitted | 17512 | 17512 | yes |
| README:27 | T790 triples ZL3b false | 195 | 195 | yes |
| README:27 | T790 triples ZL3b lost | 410 | 410 | yes |
| README:27 | T790 triples ZL3b blocked by ? | 62 | 62 | yes |
| README:27 | T790 triples ZL3b false left | 133 | 133 | yes |
| README:28 | T790 triples IT2a native | 17416 | 17416 | yes |
| README:28 | T790 triples IT2a emitted | 17347 | 17347 | yes |
| README:28 | T790 triples IT2a false | 69 | 69 | yes |
| README:28 | T790 triples IT2a lost | 138 | 138 | yes |
| README:28 | T790 triples IT2a blocked by ? | 69 | 69 | yes |
| README:28 | T790 triples IT2a false left | 0 | 0 | yes |
| README:29 | T799 triples B ZL3b native | 9498 | 9498 | yes |
| README:29 | T799 triples B ZL3b emitted | 9425 | 9425 | yes |
| README:29 | T799 triples B ZL3b false | 68 | 68 | yes |
| README:29 | T799 triples B ZL3b lost | 141 | 141 | yes |
| README:29 | T799 triples B ZL3b blocked by ? | 17 | 17 | yes |
| README:29 | T799 triples B ZL3b false left | 51 | 51 | yes |
| README:30 | T799 triples B IT2a native | 9390 | 9390 | yes |
| README:30 | T799 triples B IT2a emitted | 9373 | 9373 | yes |
| README:30 | T799 triples B IT2a false | 18 | 18 | yes |
| README:30 | T799 triples B IT2a lost | 35 | 35 | yes |
| README:30 | T799 triples B IT2a blocked by ? | 18 | 18 | yes |
| README:30 | T799 triples B IT2a false left | 0 | 0 | yes |
| README:31 | T806 rule B ZL3b native | 12865 | 12865 | yes |
| README:31 | T806 rule B ZL3b emitted | 12725 | 12725 | yes |
| README:31 | T806 rule B ZL3b false | 44 | 44 | yes |
| README:31 | T806 rule B ZL3b lost | 184 | 184 | yes |
| README:31 | T806 rule B ZL3b blocked by ? | 19 | 19 | yes |
| README:31 | T806 rule B ZL3b false left | 25 | 25 | yes |
| README:32 | T806 rule B IT2a native | 12560 | 12560 | yes |
| README:32 | T806 rule B IT2a emitted | 12538 | 12538 | yes |
| README:32 | T806 rule B IT2a false | 7 | 7 | yes |
| README:32 | T806 rule B IT2a lost | 29 | 29 | yes |
| README:32 | T806 rule B IT2a blocked by ? | 7 | 7 | yes |
| README:32 | T806 rule B IT2a false left | 0 | 0 | yes |
| README:42 | T790 ZL3b false_unreadable | 62 | 62 | yes |
| README:42 | T790 IT2a false_unreadable | 69 | 69 | yes |
| README:43 | T790 ZL3b false_numeric | 7 | 7 | yes |
| README:43 | T790 IT2a false_numeric | 0 | 0 | yes |
| README:44 | T790 ZL3b false_mixed | 61 | 61 | yes |
| README:44 | T790 IT2a false_mixed | 0 | 0 | yes |
| README:45 | T790 ZL3b false_other | 65 | 65 | yes |
| README:45 | T790 IT2a false_other | 0 | 0 | yes |
| README:45 | T790 ZL3b other, with apostrophe | 65 | 65 | yes |
| README:54 | flagged.csv rows | 0 | 0 | yes |
| README:60 | largest false share finding | F414 | F414 | yes |
| README:60 | largest false share count | 119 | 119 | yes |
| README:60 | largest false share emitted | 3290 | 3290 | yes |
| README:60 | largest false share pct | 3.6170 | 3.6170 | yes |
| README:61 | largest lost share finding | F071 | F071 | yes |
| README:61 | largest lost share count | 93 | 93 | yes |
| README:61 | largest lost share emitted | 1931 | 1931 | yes |
| README:61 | largest lost share pct | 4.8162 | 4.8162 | yes |
| README:63 | loader screens flagged | 21 | 21 | yes |
| README:63 | loaders behind those flags | t409_label_closers.words | t409_label_closers.words | yes |
| README:70 | T409 ZL3b emitted | 29055 | 29055 | yes |
| README:70 | T409 ZL3b false | 964 | 964 | yes |
| README:70 | T409 ZL3b lost | 2365 | 2365 | yes |
| README:70 | T409 ZL3b blocked by ? | 61 | 61 | yes |
| README:71 | T409 IT2a emitted | 29288 | 29288 | yes |
| README:71 | T409 IT2a false | 442 | 442 | yes |
| README:71 | T409 IT2a lost | 1087 | 1087 | yes |
| README:71 | T409 IT2a blocked by ? | 49 | 49 | yes |
| README:81 | findings: Mapped, input | 44 | 44 | yes |
| README:82 | findings: Mapped, parent only | 36 | 36 | yes |
| README:83 | findings: Helper candidate | 169 | 169 | yes |
| README:84 | findings: Static candidate | 224 | 224 | yes |
| README:85 | findings: No direct site assigned | 421 | 421 | yes |
| F902 | T386 false windows | 119 | 119 | yes |
| F902 | T386 emitted | 3290 | 3290 | yes |
| F902 | T386 share | 3.6 | 3.6 | yes |
| F902 | T060 lost | 93 | 93 | yes |
| F902 | T060 emitted | 1931 | 1931 | yes |
| F902 | T060 share | 4.8 | 4.8 | yes |
| F902 | T790 ZL false | 195 | 195 | yes |
| F902 | T790 IT2a false | 69 | 69 | yes |
| F902 | T790 ZL blocked | 62 | 62 | yes |
| F902 | T790 IT2a blocked | 69 | 69 | yes |
| F902 | T790 ZL left | 133 | 133 | yes |
| F902 | T328 ZL false | 164 | 164 | yes |
| F902 | T328 ZL emitted | 30167 | 30167 | yes |
| F902 | T328 IT2a false | 49 | 49 | yes |
| F902 | T328 IT2a emitted | 29855 | 29855 | yes |
| F902 | T799 ZL false | 68 | 68 | yes |
| F902 | T799 IT2a false | 18 | 18 | yes |
| F902 | T806 rule ZL false | 44 | 44 | yes |
| F902 | T806 rule IT2a false | 7 | 7 | yes |
| F902 | T806 rule ZL emitted | 12725 | 12725 | yes |
| F902 | T409 ZL false | 964 | 964 | yes |
| F902 | T409 IT2a false | 442 | 442 | yes |
| F902 | loader screens flagged | 21 | 21 | yes |
| F902 | findings with input | 44 | 44 | yes |
| F902 | findings parent only | 36 | 36 | yes |
| F902 | helper candidates | 169 | 169 | yes |
| F902 | static candidates | 224 | 224 | yes |
| F902 | no direct site | 421 | 421 | yes |
| F902 | CSV tables | 11 | 11 | yes |
| F902 | independent rows | 24 | 24 | yes |
