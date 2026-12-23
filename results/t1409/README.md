# T1409: recount of T082 and T083

**Verdict: supported.** All 64 checks match under the reviewed code's conventions and the reader
as it ran when the tasks were logged. Both calls follow: A/B 29.0% is not below the smallest
Latin pair (26.9%), and Ashman's D 2.70 is over 2.

No value is draw-based, so every check is exact to the last printed digit. The Latin book pairs
were not recounted and are taken as printed.

| value | logged | recount, logged reader | recount, committed reader |
|---|---:|---:|---:|
| herbal A tokens | 4,094 | 4,094 | 4,085 |
| herbal B tokens | 2,808 | 2,808 | 2,802 |
| A halves overlap, % | 66.8 | 66.8 | 66.7 |
| A/B overlap, % | 29.0 | 29.0 | 28.2 |
| pages of 50+ words | 193 | 193 | 193 |
| Ashman's D | 2.70 | 2.70 | 2.70 |
| failed checks | | 0 of 64 | 13 of 64 |

The committed scripts/vx.py keeps brace letters. The logged reader deletes them
(scripts/t796_rerun.py:22). The calls are the same under both.

## Slips in T082's and T083's files

1. scripts/t082_herbal_ab.py:18, results/t082.md:4, findings.csv:90. "Herbal A first vs second
   part" compares the first 2,500 tokens with the last 2,500 of 4,094. The two samples share
   906 tokens, so 66.8% is inflated. Disjoint halves of 2,047 overlap 53.7%. A/B at 2,047 is
   28.6%. F089's call rests on the Latin range, not on this control, so it stands.
2. scripts/t082_herbal_ab.py:14-15, results/t082.md:1. "Herbal A" and "Herbal B" are folio
   ranges, not the `$I=H` pages. They hold 4,094 of 7,961 herbal A tokens and 2,808 of 3,456
   herbal B tokens. 207 tokens on pages in the ranges are not marked herbal. With `$I=H`, A/B is
   28.7% and A first against last 2,500 is 50.6%. F089's call stands.
3. results/t083.md:9, scripts/t083_ab_bimodal.py:31. f53r scores exactly 0.05 but is binned
   below it, and f95v2 scores exactly 0.15 but is binned below it. F090's "11 A, 20 B" in the
   0.05 to 0.15 band (findings.csv:91) is 12 A and 19 B with exact bins. No other bin becomes
   mixed.
4. results/t083.md and results/t082.md no longer come out of the committed reader.
   t083_ab_bimodal.py run unedited prints t083_unedited.txt: weights 0.52 and 0.48, mean +0.200,
   six histogram cells changed,
   the same values as the recount under the committed reader. t082_herbal_ab.py was not run, since it needs numpy.

## Files

- plan.md: written and pushed before any count.
- blind.json: the plan's reading and its loader variants, pushed before any reviewed code was
  read. None reproduces the logged values: herbal A comes to 7,495 to 8,063 tokens, chiefly
  because the plan took herbal from `$I=H`.
- checks.csv: logged reader. checks_committed_reader.csv: committed reader, failures included.
- reviewed.json: both readers, and each unstated step changed alone.
- unstated.csv: the steps the reports and task rows leave open.

## Commands

Run from the worktree root on the Mac mini, data `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt`
(sha256 bf5b6d4a...). The copy the reviewed scripts read has the same hash.

| command | exit |
|---|---:|
| `nice -n 10 python3.14 -I -B scripts/t1409_recount.py > results/t1409/blind.json` | 0 |
| `nice -n 10 python3.14 -I -B scripts/t1409_reviewed.py > results/t1409/reviewed.json` | 0 |
| `python3.14 -I -B scripts/t083_ab_bimodal.py ~/Source/voynich-research x x ~/Source/voynich-log/dl > results/t1409/t083_unedited.txt` | 0 |
| `python3.14 -I -B scripts/t082_herbal_ab.py` with the same arguments (no numpy) | 1 |

Both recount scripts were run twice. blind.json, reviewed.json and both check files are
byte-identical between runs (`cmp`, exit 0).

## Independence

Before the blind push, only results/t082.md, results/t083.md, the two task rows, F089, F090,
issue #1012 and the ZL3b file were read for this task. The runner had read t156_161.py,
zl_lines, vx.py, t170_176.py, t162_169.py, t130_133.py, t184_192.py and t193_200.py in earlier
tasks. None is T082's or T083's script. No remembered code from either script was used.

The issue names surface-laptop-4 and Python 3.10. The coordinator reassigned the run to the
Mac mini with Python 3.14.
