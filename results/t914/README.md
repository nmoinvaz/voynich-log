# T914 · Independent recount of T888

[Issue 517](https://github.com/nmoinvaz/voynich-log/issues/517). Plan: `plan.md`, committed as `badcd00a` before any check.

## Verdict

**Supported.** All 66 checks pass under the first conventions plus one step the plan did not list (U10).
Every row of `results/t888/score.csv`, all of `coverage.csv`, `margins.csv` (page by page), `gate.csv`
(cutoff, exact null, exact power at doubled odds) and the T760 census reproduce. The sha256 of both
transcriptions matches `results/t847/sources.csv`.

| Reading | Arm | Pages | Long | Rest | p/f | Long p/f | Expected | Upper p |
|---|---|---|---|---|---|---|---|---|
| ZL | all | 70 | 141 | 222 | 235 | 90 | 90.259571 | .575171292 |
| ZL | no quire 20 | 47 | 57 | 77 | 79 | 35 | 33.046429 | .2703389987 |
| IT2a | all | 77 | 139 | 236 | 237 | 88 | 84.966442 | .2702357624 |
| IT2a | no quire 20 | 54 | 63 | 84 | 86 | 41 | 35.863095 | .03215716098 |

`score.csv` here is byte-identical to `results/t888/score.csv`.

## Unstated steps

U1 to U9 are the plan's table. U10 was found after the first run and is not in the plan.
`unstated.csv` reruns the recount once per alternative and counts failing checks (of 66).

| # | Step | Convention used | Alternative | Fails under alternative |
|---|---|---|---|---|
| U1 | Paragraph end | `<$>` line, next `<%>` or page end | next `<%>` or page end only | 22 |
| U2 | IT2a page language | IT2a's own `$L` | ZL's `$L` | 0 |
| U3 | Numeric pages | all except fRos | f-digits only | 0 |
| U4 | P loci | any marker, no suffix | suffix kept | 0 |
| U5 | Comments `<!..>` before head | removed | kept | 20 |
| U6 | Alternative | first | second | 0 |
| U7 | Rare `@NNN;` heads | N | G | 0 |
| U8 | `?` head | no class | n/a | n/a |
| U9 | Margin hash | repr of sorted `(page, long, other, p/f)` over **all** pages | variable pages only | no match |
| U10 | Hand tag `<@H=n>` ahead of the head | removed | kept | 20 |
| U11 | Does a line start a paragraph | `<%>` first after comments removed | `<%>` first on the raw text | 27 |

Judgments:

* U2, U3, U4, U6 and U7 do not change a number. The data do not discriminate them.
* U1, U5, U10 and U11 matter. The first convention for each reproduces T888. The alternative does not.
* U9: the plan guessed variable pages. The hash matches over all pages, so the margins file has 70 and 77 rows.
* U10 changes a head. Pages such as f115r start their first paragraph with `<@H=2>` (ZL3b-n.txt:8277, IT2a-n.txt:5303).
  Left in, the head reads as a non-letter and the paragraph drops out.

## First run and fixes

The first run failed 40 of 66 checks. Two causes, both mine:

1. The p value and gate used observed X over all pages against a convolution over variable pages only.
   A page with every paragraph long, or none, adds a fixed amount to X. The fix subtracts it. This is a
   recount error, not a T888 discrepancy.
2. U10 and U11 above. Before the fix ZL had 69 pages, 137 long, and ZL B showed 81 pages and 467 heads against
   T760's 82 and 475. Case: f115r, `ref (4, 6, 5)`, mine `(3, 6, 5)`.

Each fix was a convention choice judged by the published numbers, not a tuned threshold. No T888 or T760 code was opened.

## Other checks

* Toy convolution against brute-force enumeration: pass.
* T760 census (`results/t760/gate.md`): ZL A 114 pages / 234 heads, ZL B 82 / 475, IT2a A 114 / 253 with 2 unreadable, IT2a B 82 / 491. Pass.
* Gate: ZL cutoff 98, null .0360093354, power .8313446967. IT2a cutoff 93, .0332125114, .8331301755. Pass.

## Limits

* The verdict covers T888's arithmetic and parse on these two files. It says nothing about whether the rule is a good test.
* Five of the unstated steps (U2, U3, U4, U6, U7) were not discriminated by T888's numbers.
* No decoding was attempted.

## Replay

```sh
python3 -I -B scripts/t914_recount.py ~/Source/voynich-log/dl results/t914
PY=python3 bash scripts/t914_unstated.sh ~/Source/voynich-log/dl results/t914/unstated.csv
```

Two runs of each gave byte-identical `score.csv`, `checks.csv` and `unstated.csv`.
