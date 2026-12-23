# T1385: independent recount of T189 (#988)

**Verdict: supported.** All 24 deciding rows pass with the committed loader, under conventions taken from `t184_192.py` where the sources are silent. A and B paragraphs, and the Latin control, are each closer to their neighbor than to paragraphs from other pages (p .005, floor of 200 draws), so the continuity call follows.

| Text | Pairs, logged / own | JS consecutive, logged / own | JS random, logged / own | Exact random mean | p, logged / own |
|---|---|---|---|---:|---|
| Latin control | 1200 / 1200 | .774 / .773869 | .866 / .866132 | .865969 | .005 / .004975 |
| Voynich A | 119 / 119 | .822 / .822332 | .870 / .869424 | .869789 | .005 / .004975 |
| Voynich B | 350 / 350 | .837 / .836506 | .889 / .889113 | .889148 | .005 / .004975 |

A's drawn mean prints as .869, inside its tolerance of .00176. Its exact mean prints as .870.

The exact mean is over every cross-page pair, with no sampling. A Chernoff bound puts the chance that one draw of 500 pairs reaches the consecutive mean below 1e-52 (A), 1e-50 (B) and 1e-191 (Latin). The logged p is only the floor of its draw count.

## Disagreements with the text

- The task row and #988 say 500 random pairs drawn 50 times. The code draws 300 pairs 200 times. The report states only the 200.
- At 50 draws p cannot go below 1/51 = .0196, so the task row's `p < 0.01` could never be met as written. The three such rows are in `checks.csv` as non-deciding. The values themselves do not depend on the pairs per draw.
- Neither source says that "consecutive" skips short paragraphs. The code removes paragraphs under 20 words and then pairs neighbors. 31 of B's 350 pairs exist only that way; A has none.

## Unstated steps

| Step | Convention taken | Alternative | Effect of the alternative |
|---|---|---|---|
| draws | 200, from the report's column | 50, task row | p .0196, call fails |
| pairs per draw | 500, task row and plan | 300, code | none |
| pair rule | neighbors after short paragraphs are removed | adjacent only | B 319 pairs, .834 |
| drawing gap `<->` | splits words | joins | A .837 and .884, B 349 pairs and .838 |
| gap `<~>` | joins words | splits | B .836 |
| paragraph boundary | opens at `<%>`, an `@` locus or a new page; `<$>` ignored; a line with no readable word is dropped with its mark | `<%>` to `<$>` | B .836 |
| braces `{..}` | letters kept (committed loader) | deleted | A .820 and .867, B 351 pairs |
| pages | `f<n>r/v` only | fRos too | none |
| words | a-z only, `[a:b]` reads a, `.` and `,` split | not toggled | |
| Latin cut | first 60,000 words, 40-word paragraphs, 5 to a page | 4 to a page | 1125 pairs, .776 |
| random pool | same language, two different pages | not toggled | |
| JS base | 2, forced by values above ln 2 | natural log | not toggled |

The call holds under every toggled alternative except 50 draws. Full values are in `unstated.csv`.

B's consecutive value is .000006 above the .8365 rounding edge. The `<~>` and paragraph choices each move it to .836.

## Loader

The committed loader judges: all values reproduce under it. T189 was logged after T155 began keeping brace letters. The delete reading misses A.

## How independent

- `plan.md` was pushed first, then a first pass (`first_pass/`, commit 2f2f4321), both before `t184_192.py` or its helpers were read.
- The first pass matched A and the Latin control. It missed B: 320 pairs and .834.
- It was not blind to some loader conventions. A handover note from T1368 recorded P loci, a-z words, tags removed with no gap and `[a:b]` first. The first pass still split at `<->` and `<~>`.
- The Latin cut was a guess chosen to give the reported 1,200 pairs. The code cuts it the same way.
- The judged run adds the code's pair rule, gap rule, paragraph rule and page filter. These are fitted, not independent confirmation.
- `t1385_reviewed.py` replays the reviewed `t189()` afterwards. It prints the logged table exactly, and its consecutive values equal mine to 6 digits.

## Scope of the result

The random pairs always come from other pages. The statistic therefore cannot tell neighboring paragraphs apart from a vocabulary shared by the whole page. F191 already names page-by-page copying as an alternative.

## Rerun

From the worktree root, with `DL=../../voynich-log/dl`:

```sh
python3 -I -B scripts/t1385_recount.py $DL results/t1385/first_pass \
  --set gap=split --set pairs=adjacent --set pages=all --set para=marks
python3 -I -B scripts/t1385_recount.py $DL results/t1385
python3 -I -B scripts/t1385_compare.py $DL results/t1385
python3 -B scripts/t1385_reviewed.py ../../voynich-research $DL results/t1385
```

The first command rewrites the `options` block of the committed first pass. Its counts and values are unchanged.

Python 3.10.0, one process, below-normal priority, about 2 minutes in all. `recount.json`, `checks.csv`, `unstated.csv` and `reviewed.json` are byte-identical across two runs. The compare script stops if its checks accept the first-pass B values.
