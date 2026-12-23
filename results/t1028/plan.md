# T1028 plan: independent recount of T875

Committed before any check. Sources read so far: results/t875/README.md and plan.md, issue #478
(body and comments), issue #631. No T875 or t806 script and no T875 JSON output has been opened.

## Inputs

C:/Users/nathan/Source/voynich-log/dl/ivtff/ZL3b-n.txt and IT2a-n.txt; sha256 goes in checks.csv.

## Method

- Own IVTFF reader, Python 3.10 standard library, `python -I -B`, one process, below-normal priority.
- Paragraphs, heads, body share vectors, residuals, T and the within-page head shuffle as in the plan.
- Seed `Random('1028:ZL')` and `Random('1028:IT2a')`, 9,999 draws each.

## Order

1. Blind pass with my own reading of every unstated step. Commit and push it.
2. Read the reviewed scripts and JSON. Adopt their convention wherever the plan is silent.
3. List each such step in unstated.csv and the README, with its effect on counts and T / mean.

## Pass rule (from #631)

| Check | ZL | IT2a |
|---|---|---|
| eligible paragraphs / pages | 400 / 68 | 405 / 69 |
| heads p, t, k, f | 250, 103, 32, 15 | against the reviewed output, not published in the README |
| T / shuffle mean, 2 decimals | 1.02 | 1.01 |

- supported: every check passes under the reviewed conventions.
- refuted: any check fails under them, with a concrete case.
- undecided: a check cannot run.

The judged ratio is the one from the seeds above. The spread over 20 further seeds and the two-sided
rounding margin are reported beside it, with no verdict. p is reported, with no verdict.
Plants, gate and placebo are not recounted.
