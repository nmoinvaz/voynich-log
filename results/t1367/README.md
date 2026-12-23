# T1367: recount of T168

**Verdict: supported.** All 17 checks on T168's report rows and F170 pass, and the call is refuted (neither filler nor squeeze).

| Criterion | Target | Recount | Verdict |
|---|---:|---:|---|
| A lines | 63 | 63 | pass |
| A glyphs before it | 26.1 | 26.0794 | pass |
| A other lines | 25.2 | 25.1724 | pass |
| A change, % | +3.6 | +3.6029 | pass |
| A p | .2149 | .2292 (±.0395) | pass |
| B lines | 44 | 44 | pass |
| B glyphs before it | 46.5 | 46.5227 | pass |
| B other lines | 43.1 | 43.1375 | pass |
| B change, % | +7.8 | +7.8474 | pass |
| B p | .0005 | .00005 (±.0007) | pass |
| Call | refuted | refuted | pass |

- p is the recount's own 20,000 draws, seed 1367, compared as integers.
- The reviewed code's stream (seed 1, 2,000 draws) gives .214893 and .000500 exactly. An exact recheck of every draw
  agrees with its float comparison.
- The committed loader reproduces the logged values, so no logged-era loader is needed. Deleting the letters inside
  `{...}` gives 68 A and 46 B lines and fails 14 rows.

## Blind first pass

Committed and pushed (cd0eaf94) before any reviewed script was opened.

| Value | Target | First pass |
|---|---:|---:|
| A lines | 63 | 63 |
| A glyphs before it | 26.1 | 26.25 |
| A other lines | 25.2 | 25.19 |
| A change, % | +3.6 | +4.2 |
| A p | .2149 | .1432 |
| B lines | 44 | 44 |
| B glyphs before it | 46.5 | 46.52 |
| B other lines | 43.1 | 43.35 |
| B change, % | +7.8 | +7.3 |
| B p | .0005 | .00005 |

The call already followed. 8 of 17 rows failed (`first_pass_checks.csv`, with file:line). The pass removed apostrophes
and kept the word; the reviewed code drops the word.

## Unstated steps

The judged run takes the code's convention. The last column counts rows that fail if that one step is read otherwise
(`unstated_checks.csv`, with file:line).

| Step the report and task row leave unstated | Code | Other reading | A, B change % | Failing rows |
|---|---|---|---|---:|
| Letters inside `{...}` | `t130_133.py:19` keeps them | delete | +4.9, +7.4 | 14 |
| A comma | `t130_133.py:19` splits words | joins | +3.7, +9.4 | 14 |
| Glyph units | `song_check.py:22` `cth ckh cph cfh ch sh` are one each | letters | +4.8, +7.6 | 12 |
| Apostrophe | `t130_133.py:20` drops the word | remove the mark | +4.2, +7.3 | 8 |
| Comparison lines | `t162_169.py:187` include other one-glyph endings | exclude | +4.7, +7.9 | 7 |
| Change | `t162_169.py:189-192` ratio of means | mean of ratios | +4.9, +8.6 | 4 |
| One-word comparison line | `t162_169.py:187` left out | counts as 0 | +3.7, +7.8 | 2 |
| p sides | `t162_169.py:192` two-sided | one-sided | +3.6, +7.8 | 2 |
| `<~>` | `t130_133.py:19` removed, joining words | splits | +3.6, +7.8 | 0 |
| Paragraph start | `t130_133.py:18`, `t156_161.py:17` `<%>`, `@` or new page | `<%>` to `<$>` | +3.6, +7.8 | 0 |
| Pages | `t130_133.py:13` `f<n>r/v`, so no fRos | all | +3.6, +7.8 | 0 |
| Line with no readable word | `t130_133.py:21` dropped | kept | +3.6, +7.8 | 0 |
| One-word candidate | `t162_169.py:186` left out | included | +3.6, +7.8 | 0 |

The call stays refuted under each of these. Draw count and seed (2,000 and 1, `t162_169.py:190-191`) are also unstated.

One stated step was also checked. The task row says the other lines lose their last word too. Keeping it gives A -10.6%
and B -2.2%, which would meet the filler bar in A. That comparison is not like for like, and T168 does not use it.

## Notes

- Report line 88 prints A's raw change as .03602873765066783. Python 3.14 reproduces it (`reviewed_py314.txt`);
  3.10 gives .03602873765066761 (`reviewed.txt`), from the change in float `sum()` in 3.12. No printed value moves.
- The `@` rule splits 478 B paragraphs where `<%>` to `<$>` gives 475 (`paragraphs.json`), with no effect on T168.

No printed number in the T168 section or F170 is wrong.

## How independent

- `plan.md` and the blind pass were pushed before `t162_169.py` or its imports were opened.
- Seen before the blind pass: report line 88 (unrounded targets), the F1435 and F1437 rows, the T1362 README, and my
  notes from earlier recounts, which describe this loader's quirks. The blind pass did not adopt them.
- After the blind pass, the judged code was written with the reviewed conventions in view. It imports no reviewed
  script. `t1367_reviewed.py` then found the same 234 A and 478 B paragraphs, word for word in glyphs.

## What ran

One process at below-normal priority, standard library, Python 3.10.0 unless noted. Data:
`dl/ivtff/ZL3b-n.txt`, sha256 `bf5b6d4a...beccafc`; the research copy the reviewed code reads is byte-identical.

| Command | Exit |
|---|---:|
| `t1367_recount.py` at cd0eaf94, `DL/ivtff results/t1367/first_pass` | 0 |
| `scripts/t1367_recount.py DL/ivtff results/t1367` | 0 |
| `scripts/t1367_reviewed.py RESEARCH DL results/t1367` | 0 |
| the same with Python 3.14, output kept as `reviewed_py314.txt` | 0 |
| `scripts/t1367_compare.py DL/ivtff results/t1367` | 0 |

`DL` is `../../voynich-log/dl` and `RESEARCH` is `../../voynich-research` (816e49d8), from the worktree root. Each
command ran twice, with byte-identical outputs. The compare script's negative control moves every target past its
allowance, and every moved row fails.
