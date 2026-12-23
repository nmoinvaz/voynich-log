# T1310: recount of T348

**Verdict: supported.** Under the reviewed code's conventions, all 37 deciding values match, and so do
the other 41. All ten pair counts match exactly. Every number in F350 reproduces.

This supports T348's numbers, not its reading. F350 already records F353's correction to the null.
That correction was not retested here.

## Result

| Row | n | ZL O/E | ZL z | IT2a O/E | n (IT2a) |
|---|---:|---:|---:|---:|---:|
| Line openings | 3311 | 0.416 | -16.48 | 0.403 | 3277 |
| Post-gap openings | 452 | 0.604 | -5.44 | 0.613 | 465 |
| Word straight above | 19984 | 1.105 | 7.08 | 1.113 | 19328 |
| Same word index | 18500 | 1.059 | 3.85 | 1.074 | 18077 |
| Half-line shift | 19984 | 1.021 | 1.37 | 1.011 | 19328 |

Post-gap halves in ZL: 0.505 (z -4.73) and 0.700 (z -3.03). checks.csv has every value, its
tolerance, the exact-null value and the source line.

## Independence

- The plan and then the first-pass counts (commit 9c96a7fb) were pushed before any T348 or T343
  script was opened. No T348 or T343 log was opened at all.
- I do not remember T348's code. Before the plan I read recent handover notes. They mention that
  some other scripts drop fRos, join words at `<~>` and start a paragraph at `@`. The plan took none
  of the three.
- A parser stop on a `<@H=2>` hand tag led to one plan amendment, pushed before any count.
- A one-batch timing run preceded the first pass. Nothing changed between them.

## First pass

The plan's own conventions passed 14 of 29 deciding values. All ten n differ (ZL line openings 3378
against 3311, post-gap 527 against 452, straight above 20405 against 19984). Six O/E or z values also
fail. The causes are the unstated steps below.

## Unstated steps

The reports and the task row state none of these. unstated.csv reverts each one alone against the
reviewed convention and counts the deciding values that then fail.

| Step the code takes | Effect of not taking it (ZL) |
|---|---|
| Only pages with `$L=A` or `B` | line openings 3385 pairs, straight above 20268 |
| Words with any character outside a-z are dropped | line openings 3303 pairs, straight above 20109, O/E .416 to .402 on openings |
| Only the first block after a gap counts | post-gap 519 pairs, O/E .60 to .67, z -5.5 to -5.0; 6 fails |
| Locator `@` also starts a paragraph | 2 to 12 more pairs without it |
| Offsets count one per space; the shift wraps at length + 1 | straight above O/E 1.105 to 1.095, z 7.07 to 6.41 |
| Shuffled pages alternate between halves (first pass: first half, second half) | only half values move; 4 post-gap fails |
| Locator set `@+*=~&` | none: no other locator on P loci |
| `<~>` joins words | none on any row |

T348 read its data from a sibling research folder. Those two files have the same sha256 as the
`dl/ivtff` files read here (counts.json).

The tolerances do not see every step: on IT2a, reverting the offset rule fails no value.

## Text slips

1. `findings.csv:351` (F350) says words opening a block after a stem gap, and
   `results/t348_ZL3b-n.md:8` and `results/t348_IT2a-n.md:8` say post-gap openings. The code counts
   only the first gap of each line (`scripts/t348_vertical_avoid.py:36`).
2. `tasks.csv:349` says the word straight above is found by glyph offset. The offset also counts one
   per word break (`scripts/t348_vertical_avoid.py:18`).
3. `results/t348_ZL3b-n.md:11` and `results/t348_IT2a-n.md:11` say half a line to the right. The
   position wraps past the line end, so for later words it is to the left.

## Commands

Standard library only, python3.14, one process. `IVTFF` is `~/Source/voynich-log/dl/ivtff`.

| Command | Exit |
|---|---:|
| `nice -n 10 python3.14 -I -B scripts/t1310_recount.py IVTFF results/t1310 > results/t1310/counts.log` | 0 |
| `nice -n 10 python3.14 -I -B scripts/t1310_judge.py IVTFF results/t1310 > results/t1310/judge.log` | 0 |
| both again into a scratch folder | 0, 0 |
| `cmp` of counts.json, counts.log, judged.json, judge.log, checks.csv, unstated.csv | 0 each |

The issue names surface-laptop-4 and Python 3.10. This ran on the Mac mini. No solver was used. No
decoding was attempted.
