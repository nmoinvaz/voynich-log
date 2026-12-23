# T1567 plan (issue #1170): recount of T1282

Written before any count. No t1282 script has been read, imported or run.

Solver at task start: 73d38a1c (built, not used; this recount is Python only).

## What was read

- `results/t1282/` (report, plan, both run folders are in it), the T1282 and T1567 rows of
  `tasks.csv`, F1365.
- A search of `tasks.csv` and `findings.csv` for "T1282" also printed the T1284 and T1510 rows and
  F1439. They concern the 20,000-exchange rerun. No T1284 or T1510 file was read.
- The first lines of the four data files, to see their layout.
- A memory index line naming a T1282 handover ("control-failed, BH floor lesson"). The note itself
  was not opened. No memory of T1282's code.

## Inputs

| File | sha256 |
|---|---|
| dl/ivtff/ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| dl/ivtff/IT2a-n.txt | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |
| dl/dioscorides/dioscorides.xml | e2a2175c5ca1c1a2313c5816bc79c7fa1c9103766fcad193356d0c13ce6746bc |
| latin/vers.tsv (research checkout) | ccbb4145e1e00f3f5a55259a47e661da39d514ebe53618eacf98f956db4c6b34 |

All four match the hashes in T1282's plan.

## Parse steps

IVTFF, ZL3b and IT2a:

1. Page: a `<fN>` header (fRos included). `$I` and `$L` come from its `<!...>` comment.
2. Line: a locus line whose two-letter type starts with `P`, after any locus prefix. File order.
3. Paragraph first line: the raw text contains `<%>`.
4. Remove `<!...>`. Turn `<->` and `<~>` into breaks. Remove every other `<...>`.
5. `[a:b]` becomes `a`. Braces are removed, content kept. Apostrophes are removed.
6. Split on `.`, `,` and white space. Drop empty words.

Macer: group `vers.tsv` rows by `notice`, rows are verses in file order, `texte_edite` is the text.
Casefold, j to i, v to u, words are `[a-z]+`. Keep notices with at least 6 verses, drop verse 1.

Dioscorides: each `div` with `subtype="chapter"` (the preface included). Its text is that of the
element without `note` and `head` elements and without nested chapters; text that follows a removed
element stays. Lowercase, words are runs of characters for which `str.isalpha` holds, after NFC.
Cut into 10-word lines. Keep chapters with at least 6 lines, drop line 1.

## Units and statistic

- Herbal A: `$I=H`, `$L=A`, at least 6 paragraph lines. Non-herbal Currier A: `$L=A`, `$I` not `H`,
  at least 6 lines.
- n = the unit's line count, first lines included. Height = i / n, i from 1 among all n lines.
- Kept lines: those that are not a paragraph's first line.
- Tested types: words without `?` found in the kept lines of at least ceil(0.2 N) of the N units.
- Statistic: population variance of the heights of all the type's occurrences.
- Exchange: inside each unit, words permute over the kept word slots. 1,000 exchanges. Only the
  slots that tested words land on matter, so they are drawn with `random.sample` per unit.
- p = (1 + exchanges with variance <= observed + 1e-12) / 1001.
- BH step-up over all tested types of the set. Template type: adjusted p < .01.

## Plant

50 plants per reading. round(0.3 N) units at random, h uniform in [0.2, 0.9]. On each, the kept
line whose height is nearest h (ties: the earlier line; lines without words skipped), one random
word replaced by `PLANT`. Found: adjusted p of `PLANT` < .01.

Only `PLANT`'s hits, its adjusted p, m and the unit count are written for a plant. No real type's
p is printed or written. Herbal A is not scored and the non-herbal comparison is not run.

## Seeds

`random.Random` on the strings `t1567:...`. These are my own draws, not T1282's. All loops run over
sorted or file-ordered lists, so hash seeds cannot move a value (`-I` ignores `PYTHONHASHSEED`).

## Tolerances

Draw count: 1,000 exchanges and 50 plants, from T1282's plan. Changed if its code ran others.

Exact rows (to the last printed digit): page, line, unit, notice and type counts of the unplanted
sets, pass bars, exchange count, the floor 1/1001, planted page count, types needed at the floor
(ceil(m / 10.01)), gradus' observed variance.

Draw-based rows:

| Value | Tolerance |
|---|---|
| Plants found, plants at the floor (of 50) | 4 SE of the difference, pooled as the issue gives (pbar from both runs, n = 50), times 50, plus .5 |
| Types found at BH .01, Macer and Dioscorides | the same, n = the type count |
| Smallest and largest m over 50 plants | 4·sqrt(2)·sd + .5; sd of that endpoint over 1,000 replicate sets of 50 plants (no exchanges) |
| Plant's adjusted p, ends of its range | 4·sqrt(2)·sd(m endpoint)/1001 + .0005 |
| Smallest BH p, Macer and Dioscorides | 4·sqrt(2)·sd + .00005; sd of the value over 20 further exchange seeds |

The issue's pooled rule carried through BH (raw p at the floor, times m/k) would allow about .1 on
Macer's .0247. It could not fail, so the tighter seed spread above is the deciding bound. If a value
passes the issue's bound but not this one, the report says so and the issue's bound decides.

## Deciding rows

Every number in F1365, and the set counts in T1282's report table. The three gates: plant ZL3b
fails (found < 40), plant IT2a fails, Macer fails (0 types). The call: control-failed, Herbal A not
scored. Other numbers in T1282's report (which four types sit at the floor, gradus' variance, .0105)
are listed for information.

supported if every deciding row passes and gates and call follow; refuted if one fails; undecided if
a check cannot run.

## Output and running

`scripts/t1567_count.py OUTDIR` writes `values.txt`, `plants_ZL3b.csv`, `plants_IT2a.csv` and
`latin.csv`. `scripts/t1567_run.sh` runs it under `python3.14 -I -B` at `nice -n 10`, one process,
into `run1` and `run2`, then `cmp`. `checks.csv` is built after the counts are committed.
