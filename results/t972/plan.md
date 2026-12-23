# T972 plan: replay of T414 (written before any replay run)

Issue #575. T414's committed scripts run unchanged from the worktree (origin/main ff4589cb), with their own seeds. No patched copy is needed. Output goes to `results/t972/replay/`. Runner: `scripts/t972_run.sh` (one process, nice 10, `uv run --with numpy python -I -B`, 2 h cap per step).

Arguments of every step except the report: `~/Source/voynich-research ~/Source/voynich-log/dl/bible <work> ~/Source/voynich-log/dl`, then:

| Step | Script | Further arguments |
|---|---|---|
| p12 | t414_p12.py | replay/raw |
| p1b | t414_p1b.py | replay/raw |
| word1 | t414_boot.py | replay/boot 1 ZL 20 |
| word2 | t414_boot.py | replay/boot 1 IT2a 0 |
| word3 | t414_boot.py | replay/boot 7,5,3 ZL,IT2a 0 |
| glyZL | t414_boot.py | replay/boot 2,4,9,10 ZL 200 |
| glyIT | t414_boot.py | replay/boot 2,4,9,10 IT2a 20 |
| seeds | t414_t219_seeds.py | replay/t219_seeds.md |
| bh | t414_bh.py | replay |
| gly68 | t414_boot.py | replay/boot 6,8 ZL,IT2a 20 |
| report | t414_report.py | replay (only argument) |

## Expected time

One 20-shuffle evaluation, timed on the current data without printing any value: item 6 1.9 s, item 8 3.1 s, items 1 and 7 about 4.7 s, items 2, 4 and 9 0.5-0.7 s. The full T414 draw counts (1,000 for item 6, 200 for items 2, 4, 8, 9, 10 and item 1 ZL A) come to about 1.5 to 2 h, over the 1 h limit. The subset below is about 1 h.

## Declared subset

Chosen before any replay output.

- Run in full: p12, p1b, seeds, bh, report; every estimate and leave-one-quire-out run of all items; all draws of items 2, 4, 9 and 10 on ZL. Every number in F462 and F463 is in this part.
- Reduced to 20 draws: items 6 and 8 (both transcriptions), items 2, 4, 9, 10 on IT2a, and item 1 on ZL (the failed word bootstrap; T414 logged 200 draws for layout A only). Each draw is seeded by its index, so the 20 draws are compared one for one with the first 20 stored draws. The bootstrap intervals of these cells are not replayed.

## Comparison

JSON values and markdown tables against `results/t414/`, then each number quoted in `SUMMARY.md`, F462 and F463. A decisive number differs if it does not reproduce at its logged precision. Verdict by the issue's rule.
