# T1364: recount of T131 and T136 (line-final m at paragraph ends)

**Verdict: supported**, under the loader T131 and T136 ran with. All 48 deciding values match and
both calls (refuted, refuted) follow. **With the loader as committed now, 32 of the 48 values fail.**
Both calls still hold under it. Which loader counts is a ruling: T1319 judged the same case (T089)
under the loader as run.

## The loader

The committed `t130_133.zl_lines` keeps the letters inside ZL's `{...}` ligature groups. The run
behind the reports deleted them. The T155 row of tasks.csv records that change (also F152, F885).
The repo holds no earlier version of the script. The brace rule was found after a mismatch, so it
rests on T155's record and on the exact reproduction, not on the blind pass.

| Band | Final, -m | Other, -m | Ratio | Committed code: other, -m | Ratio |
|---|---|---|---:|---|---:|
| <= 6 words | 249, 6.8% | 157, 7.6% | .89 | 159, 8.2% | .84 |
| 7-9 words | 171, 7.6% | 537, 15.3% | .50 | 546, 15.0% | .51 |
| 10+ words | 55, 16.4% | 1,298, 23.8% | .69 | 1,286, 23.9% | .69 |
| fill < 0.8 | 363, 7.2% | 122, 12.3% | .58 | 121, 14.0% | .51 |
| fill 0.8-1.0 | 87, 13.8% | 552, 21.6% | .64 | 562, 20.1% | .61 |
| fill > 1.0 | 25, 4.0% | 1,318, 20.4% | .20 | 1,308, 20.8% | .38 |

The final-line columns are those of the reports. With the committed code the word-count final
columns are unchanged, but the fill-band ones read 361 and 7.2% under .8, 89 and 12.4% from .8 to
1.0, and 25 and 8.0% over 1.0 (checks.csv, `committed_code`).

## Blind pass

43 of the 48 values differ in the blind pass (pass1.txt, commit 0397468b). Both calls already
matched.

## Unstated steps

The plan's readings are in plan.md. "Fails" counts checks that fail when that one step alone is
taken the other way. Effects on every value are in unstated.csv. No single step changes a call.

| Step | Reading that reproduces the reports | Blind pass | Fails |
|---|---|---|---:|
| `{...}` letters | deleted | kept | 32 |
| pages | only f<n>r/v, so fRos is left out | all B pages | 23 |
| words | only a-z tokens, before taking the last word | every token | 27 |
| `<~>` | removed, no word break | word break | 10 |
| glyphs | ch, sh, cth, ckh, cph, cfh count as one | EVA characters | 22 |
| fill exactly 1.0 (244 lines) | goes in "> 1.0" | goes in "0.8-1.0" | 17 |
| comma | breaks a word | same | 29 |
| `[a:b]` | takes a | same | 39 |

Also unstated and read the same way in both: the page median runs over all the page's B paragraph
lines, and ratios come from unrounded shares.

## Text slips

1. results/t135_137.md:15-16: the bands read "0.8-1.0" and "> 1.0", but the code puts fill exactly
   1.0 in "> 1.0" (scripts/t135_137.py:48-49, `lo <= fill < hi`). 244 lines sit at exactly 1.0.
2. findings.csv:130 (F129): "half to two-thirds as much" for ratios .50 and .69. .69 is above
   two-thirds.
3. results/t130_133.md:13-15 and results/t135_137.md:14-16 do not reproduce from the committed
   scripts, and neither report says so. The comment at scripts/t130_133.py:19 marks the later change.

The T136 call rests on two bands. The "> 1.0" band has 25 final lines, under the 30 the rule asks,
so its .20 (.38 with the committed loader) does not enter the call. F134 quotes it with that count.

## What ran

macOS, Python 3.14, `nice -n 10`, one process. The issue names surface-laptop-4 and Python 3.10;
this run was on a Mac. Data: dl/ivtff/ZL3b-n.txt, sha256
bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc, identical to the copy the
reviewed code reads.

| Command | Exit |
|---|---:|
| `nice -n 10 python3.14 -I -B scripts/t1364_recount.py` (blind pass) | 0 |
| `nice -n 10 python3.14 -I -B scripts/t1364_checks.py` | 0 |
| `nice -n 10 python3.14 -I -B scripts/t1364_explore.py` (exploratory) | 0 |

Two runs of each gave identical output (`cmp`). run1.txt and run2.txt hold the check runs.

t1364_explore.py was written after the results were seen. It tries 192 parse variants. Exactly one
gives all 30 table values.

After the blind pass was pushed, `t130_133.zl_lines` was imported once to compare with the rebuild of
the committed code: 2,466 lines each, no difference in page, paragraph-final flag or words. The reviewed
scripts were not run end to end.
