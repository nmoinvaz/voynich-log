# T1680: does a page that leans to sh also lean to qo and k, with shared words counted once?

**Verdict: refuted.** A page's three leans show no link. The mean of the three correlations of page
scores is .016 in `IT2a` (p .40). The bar for refuted is p above .05.

![Mean correlation against its null and the planted copies](result.svg)

## Deciding values (`IT2a`, named order)

| Value | Result | Bar | Met |
|---|---:|---|---|
| Pages shared by ch/sh and o/qo | 21 | at least 3 | yes |
| Pages shared by ch/sh and t/k | 73 | at least 3 | yes |
| Pages shared by o/qo and t/k | 21 | at least 3 | yes |
| Forecast: planted copies with p below .01 | 997 of 1,000 | at least 970 | yes |
| Positive control | 20 of 20 | at least 18 | yes |
| p of the mean r (.016; 3,999 permutations at or above) | .400 | < .01 supported, > .05 refuted | refuted |
| Null arm, unplanted copies with p below .01 | 1 of 20 | none, reported | |

## Each two pairs (not deciding)

| Two pairs | `IT2a` pages | r | p | Same sign | `ZL3b` pages | r | p | Same sign |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ch/sh and o/qo | 21 | -.154 | .737 | 9 of 21 | 20 | -.093 | .650 | 10 of 20 |
| ch/sh and t/k | 73 | +.019 | .463 | 34 of 73 | 76 | +.012 | .501 | 32 of 76 |
| o/qo and t/k | 21 | +.184 | .165 | 12 of 21 | 21 | +.222 | .143 | 12 of 21 |
| mean | | +.016 | .400 | | | +.047 | .332 | |

p is one-sided, toward a positive link.

Among the pages with all three scores, the three leans point one way on 5 of 21 in `IT2a` (24%) and
4 of 20 in `ZL3b` (20%). Chance is near 25%.

## By Currier language (not deciding)

Currier A has too few pages for o/qo (2 shared with ch/sh in either file), so it has no statistic.

| Currier B | `IT2a` pages | r | p | `ZL3b` pages | r | p |
|---|---:|---:|---:|---:|---:|---:|
| ch/sh and o/qo | 19 | -.117 | .679 | 18 | +.063 | .409 |
| ch/sh and t/k | 64 | +.014 | .456 | 64 | +.009 | .468 |
| o/qo and t/k | 19 | +.172 | .234 | 18 | +.178 | .243 |
| mean | | +.023 | .416 | | +.083 | .256 |

## Other readings (not deciding)

| Reading | Mean r | p | Verdict under the same bars |
|---|---:|---:|---|
| `IT2a`, named order (deciding) | +.016 | .400 | refuted |
| `ZL3b`, named order | +.047 | .332 | refuted |
| `IT2a`, count order | +.032 | .345 | refuted |
| `ZL3b`, count order | +.067 | .265 | refuted |
| `IT2a`, section and hand also held, named order | +.033 | .291 | refuted |
| `ZL3b`, section and hand also held, named order | -.027 | .556 | refuted |

The count order also passed its own forecast (998 and 1,000 of 1,000) and positive control (20 of 20
in both files).

## How far "refuted" reaches

* A lean shared by all three pairs at SD .6 log-odds per page, with no other lean, would almost surely
  have shown. The lowest mean r of 1,000 such copies was .19, against .016 observed.
* A smaller shared lean was not tested for power.
* When each pair also had its own lean at SD .6, p was below .01 in only 152 of 200 copies (76%). So
  a shared part beside separate habits is less firmly excluded.
* o/qo is only the words in no other list: 847 mid-line tokens in `IT2a`, against 5,018 with shared
  words kept. Two of the three correlations rest on 21 pages. The third, ch/sh with t/k on 73 pages,
  is the flattest (+.019).
* This says nothing about the o/qo choice inside words such as `qokedy` or `okaiin`.

## Where the task or the plan was wrong

* The rule gives shared words to "the pair with the fewest tokens" and names the order t/k, ch/sh,
  o/qo. With shared words kept, ch/sh has the fewest (4,279), then t/k (4,795), then o/qo (5,018).
  The plan let the named order decide and ran the count order beside it. Both give refuted.
* Counting shared words once does not give o/qo back its pages. It loses every shared word under
  either order, so it keeps the 21 pages it had in T1675. The gain is in t/k, from no page to 90.
* The wrapper is `scripts/t1680.py`, which fits the issue's `scripts/t1680*.py` but not the
  `scripts/t1680_*` of the task message.
* The branch is based on `runs/i1278-t1675`, not `origin/main` as the issue says, on the
  coordinator's instruction.

## Commands

From the repository root. `DL` is `~/Source/voynich-log/dl`, `<scratch>` an empty folder. Python
3.14 standard library, `nice -n 10`, at most 2 processes. Each phase command was run again with
`--count-order`.

| Command | Commit holding its output | Exit |
|---|---|---:|
| `python3.14 -B -s scripts/t1680.py check` (self-test) | | 0 |
| `python3.14 -B -s scripts/t1680_premise.py DL` | 0b0efd60 | 0 |
| `bash scripts/t1680_phase.sh cells DL` | 88955d88 | 0, 0 |
| `bash scripts/t1680_phase.sh forecast DL` | 9d0c86c7, a24f6d23 | 0, 0 |
| `bash scripts/t1680_phase.sh control DL` | 372c4add, a24f6d23 | 0, 0 |
| `bash scripts/t1680_phase.sh scores DL` | b82d9656 | 0, 0 |
| `bash scripts/t1680_phase.sh result DL` | 17005b02 | 0, 0 |
| `bash scripts/t1680_repeat.sh DL <scratch>` | this one | 0 |
| `python3.14 -B -s scripts/t1680_graph.py` | this one | 0 |

The repeat made all 25 JSON files again under `PYTHONHASHSEED=1`. All were byte-identical to the
committed files. `result.svg` was also byte-identical on a second draw.

The graph imports the repository's `scripts/data_graphs.py` unchanged.

## Files

* `plan.md`: the rule, committed before any value it judges.
* `premise.json`: twin tokens per pair with shared words kept.
* `cells_*.json`: tokens and `V` per page and pair, and the token and page counts.
* `forecast_*.json`, `control_*.json`: the gates.
* `scores_*.json`: page scores, committed before any correlation.
* `result_*.json`, `agreement_*.json`: the correlations and sign agreement.
* `count_order/`: the second reading.
* `result.svg`: the graph.
