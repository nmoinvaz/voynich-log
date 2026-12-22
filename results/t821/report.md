# T821: do the nine findings that rest on ZL's drawing gaps hold on IT2a's own gaps?

Five of the nine findings hold on IT2a's own `<->` marks (F361, F454, F790, F822, F829). Four cannot be tested: F478, F833 and F855 because IT2a has no doubtful spaces or commas for the producers to read, and F818 because its stop line is hardcoded. No finding differs.

## Per finding

| Finding | Producer | IT2a units | Score | Gate | Verdict |
|---|---|---|---|---|---|
| F361 | T339 | 662 `<->` marks; B hapax insertion candidates | drawing gap .041 vs .028 (1.46x, p .366); any flag 1.46x, p .3657; uncertain space and alternate reading 0 | control "Voynich B + 3% gibberish nulls" +3.00, p .0002 | **holds** (refuted: ratio under 1.1 or p over .2 not met) |
| F454 | T389 | IT2a as the Voynich text and as the poured lines; 9 items, 16 texts in stage 1 | 7 of 9 items Voynich-specific, items 5 and 7 generic, same items as ZL; panel positives 0/14, 1/14, 0/14, 1/19, 1/19, 1/19, 0/19 | V10 from the loaded IT2a; shuffled IT2a negative on all seven Voynich-specific items except 10, whose shuffled result the report does not count (positive on IT2a at .7765, negative on ZL at .7766) | **holds** |
| F478 | T422b | none: IT2a marks 0 uncertain spaces | none | plant p = r0/(1-r0) is 0, OR undefined | **untestable** by construction |
| F790 | T646 | IT2a in the GC2a slot, 40 of 42 rows testable | 37 replicate, 3 weaker (1f, 1h, 6a), 0 contradict, 2 not testable (1e, 4a); 7b A .043, B .048, copy-driven | bars and controls as logged | **holds** (stands, 92% against the 80% bar) |
| F818 | T729 | none | the `0 of 452` line is hardcoded (t729_marks.py line 61) | not reached | **untestable here** |
| F822 | T732 (exchange) | 465 post-stem pairs on 90 pages; M = 180 pairs on 68 pages | GC2a's words 23 vs 14.0 expected, O/E 1.65 (1.38 to 1.99), p .0007; IT2a's own words on all 465: 50 vs 33.9, O/E 1.47, p .0005 | 20 of 20 detected, 1 of 20 false, testable | **holds** (carries) |
| F829 | T739 | 16 opener subsets from E 4.3 to 126 | binomial detection 80% from E 40.1; largest rise 15.5 points; false positives at most .0483; fixed and mid-p fail as logged | sweep and real unit only; regate not rerun | **holds** |
| F833 | T734 | not rerun | none | edits ZL's 2,698 doubtful commas; IT2a has 0 | **untestable** |
| F855 | T757 | not rerun | none | same | **untestable** |

Beside F833 and F855, no verdict: IT2a as read is F790's panel. 37 of 40 testable rows replicate, none contradicts, and 7b sits at A .043 and B .048, both under the .062 line that T734 reached only by joining ZL's commas. Row 10c replicates on IT2a.

F790's logged text already reads "none contradicts by the issue's rule". Under the plan's stricter reading of 7b (the script's opposite verdict) the call was in doubt on GC2a. On IT2a both readings stand.

## Reproduction through the wrapper (map `id`, ZL3b to ZL3b)

| Producer | Result |
|---|---|
| T339 | `t338_339.md` byte-identical |
| T422b | `t422b.md` byte-identical |
| T729 | `marks.md` byte-identical |
| T732 | gate, score and inventory files identical; only the hand-written Notes of `t732.md` differ |
| T739 | sweep, real, recommendation and regate files identical; only the hand-written Notes of `t739.md` differ |
| T646 | 39 of 39 job outputs match the stored rows except one `t419b` cell (B 0.34 vs 0.36, the mismatch T646's own control showed); all 47 score rows equal the logged ones |
| T389 | `stage1.md`, `stage2.md` and `verdicts.md` byte-identical; all 169 raw rows equal the logged rows within 1e-9, 10 rows differ by 1 ulp |

## Reruns

| Check | Result |
|---|---|
| T339, T729, T732, T739 on IT2a rerun | byte-identical except `steps.log` (embeds the output path) |
| T646 on IT2a rerun | 72 of 72 output files byte-identical |
| T389 on IT2a rerun | rows identical apart from `secs`; `stage1.md`, `stage2.md`, `verdicts.md` byte-identical |

## What ran

| Arm | Exit codes |
|---|---|
| T339, T729, T732, T739 on ZL and IT2a | all 0 |
| T389 ZL and IT2a, stages 1a to 2b and report | all 0 (ZL stage 2b and report first exited 1 on missing `dl/regimen`, rerun after the copy) |
| T646 ZL, 39 jobs | all 0 except t636 (1, "Calibration failed... scores withheld", output identical to the logged one) |
| T646 IT2a, 40 jobs | all 0 except t611, t630, t636 (1; they check ZL's logged counts) |

Input files missing on dh170 were copied by the coordinator and hash-matched: `Korean.xml`, `Finnish.xml`, `dl/gaskell/gib/` (38 files), the full Bible set (108 xml), `dl/regimen/` (106 files). t402 matches the logged run only with all 108 Bibles.

## Notes

- Map `it2a` swaps ZL3b-n.txt for IT2a-n.txt. Map `exchange` swaps both names, so T732's "ZL3b" rows are IT2a's own words and pairs. This report relabels them.
- "ZL's words at IT2a's gaps" has no producer and stays held, as in T797.
- F790's GC gap-flag rows L1 and L5 were not rerun: it needs an edit to `t442_load.gap_loci`.
- Graph: `t821_f829.svg`, binomial and fixed plant detection by E on both readings.
