# T1042 · Recount of T948 (f49v and f76r margin columns, 1998 to ZL3b)

**Supported.** Rebuilt from the issue 551 rule and the T948 plan and README alone, the recount
reproduces every T948 count on both pages. E6 F agrees with ZL3b at 23 of 25 comparable positions,
with the same two `r` against `s` differences on f49v and the same four omitted `e` against `*`.
Coverage on f49v is exactly 80%, so the pass depends on the integer comparison 16 x 5 >= 20 x 4.

| Quantity | f49v T948 | f49v recount | f76r T948 | f76r recount | Both T948 | Both recount |
|---|---:|---:|---:|---:|---:|---:|
| Positions | 26 | 26 | 9 | 9 | 35 | 35 |
| Plain in ZL3b | 20 | 20 | 9 | 9 | 29 | 29 |
| Comparable (E6 F) | 16 | 16 | 9 | 9 | 25 | 25 |
| Agreeing (E6 F) | 14 | 14 | 9 | 9 | 23 | 23 |
| Literal, high codes included | | | | | 23 of 27 | 23 of 27 |

| Edition, witness F | Comparable T948 | Comparable recount | Exact T948 | Exact recount |
|---|---:|---:|---:|---:|
| E3 | 26 | 26 | 22 | 22 |
| E4 | 25 | 25 | 23 | 23 |
| E5 | 25 | 25 | 23 | 23 |
| E6 | 25 | 25 | 23 | 23 |

Differences: f49v ordinal 3 (ZL `r`, F `s`, ZL3b-n.txt:2137, text16e6.evt:11267) and ordinal 8
(ZL `s`, F `r`, ZL3b-n.txt:2147, text16e6.evt:11287). Omitted plain signs, ZL `e` against F `*`:
f49v ordinals 5, 13, 20, 24. No extra historical keys. A one-row shift of the key leaves 11
comparable positions and 0 agreeing, which is far below 90%.

## Checks

32 checks in [checks.csv](checks.csv), 0 failing (no file:line to list). They cover the four
edition digests, the ZL3b digest, the classifier self-test, position, plain, comparable and
agreeing counts per page and pooled, both cutoffs in integers, the differences, the omitted signs,
the literal count, E3 to E6 F, extra keys and the shift control.

Cross-checks after the recount, against T948's tables:

| Comparison | Result |
|---|---|
| [positions.csv](../t948/positions.csv), 2275 rows (700 witness rows with column records, 1575 all-missing rows for witnesses with none) | with my blind conventions 2 rows differ, both E6 U on f49v (results/t948/positions.csv:2147 and :2154); with the reviewed conventions 0 differ ([vs_t948.csv](vs_t948.csv), [vs_t948_reviewed.csv](vs_t948_reviewed.csv)) |
| [summary.csv](../t948/summary.csv), 195 rows of zl_plain, comparable, agree | 0 differ under either reading |
| [exceptions.csv](../t948/exceptions.csv), 12 rows | same ordinals, same signs and same status as my not-agreeing rows in [positions.csv](positions.csv) |

The two differing rows are E6 witness U, f49v L.11 and L.18 (text16e6.evt:11301 and :11329,
`r{&192}`). I counted `{&192}` as a high-code unit, so the sign is multi; T948 removes it as a
comment, so the sign is plain `r`. Witness U is descriptive only and E6 F has no `{&..}` on these pages.

## Unstated steps

See [unstated.csv](unstated.csv). Each convention was toggled and the whole witness table diffed
([toggles.csv](toggles.csv)). Eight toggles, one changes anything: `{&NNN}` as a comment changes
the E6 U f49v row above. None changes E6 F or any decision number. All eight at once also change
only that row.

## How independent

* Written from issue 551, results/t948/README.md and plan.md. No T948, T748 or T442 script was
  opened or run before the blind pass matched the counts. The reviewed scripts were read afterward
  only to fill the unstated-steps table.
* Before plan.md was frozen I printed the first 16 f49v rows of E6 (all witnesses) and the ZL
  margin lines to learn the formats. No comparison had been made. plan.md was pushed at 64850a41.
* The ZL3b digest check was added after the blind pass, using the digest in results/t948/hashes.csv.
* The 1998 files were not on this machine. I fetched the four editions from the URLs in
  results/t748/sources.md (rate limiting needed retries); all four digests equal the manifest.
  The ZL digest is the one T948 recorded. The nine-file manifest beyond those five was not checked.
* The same transcription files feed both counts, so this shows the counting is reproducible, not
  that the transcriptions are accurate or independent.

## Runs

| Command | Exit | Time |
|---|---:|---|
| `bash scripts/t1042_run.sh results/t1042` | 0 | a few seconds |
| second run into the scratchpad | 0 | a few seconds |

The two runs are byte-identical (`cmp` on every generated file). The runner sets below-normal
priority inside the script and uses one process.

```sh
bash scripts/t1042_run.sh OUTDIR   # from the worktree root; needs dl/ivtff/ZL3b-n.txt and dl/t1042_e/*.evt.gz
```

Files: [checks.csv](checks.csv), [positions.csv](positions.csv), [witnesses.csv](witnesses.csv),
[toggles.csv](toggles.csv), [unstated.csv](unstated.csv), [vs_t948.csv](vs_t948.csv),
[vs_t948_reviewed.csv](vs_t948_reviewed.csv), [verdict.txt](verdict.txt), logs.

## Disagreements with the text

None on any decision number. T948's summary lists every witness code in each edition, including
witnesses with no column record; this recount lists only witnesses that have one. T948's gate
(synthetic round trip, forced shift, replay) was not rerun; the recount has its own self-test and
shift control.
