# T1005 plan

Committed before any count. An independent recount of T988's manuscript cells (#608).

## Claim under test

| Measure | ZL3b | IT2a |
|---|---:|---:|
| paragraphs | 491 | 492 |
| kept lines | 2,441 | 2,408 |
| kept words | 16,751 | 16,142 |
| units | 284 | 285 |
| unit tokens | 10,696 | 10,178 |
| R | 1.121 | 1.101 |
| p, paragraph flips | .067 | .103 |

## What was read before this file

Issue #608. The rule and comments on #591. `results/t988/plan.md` and `README.md` at 4a2ba5c7.
The head of `dl/ivtff/ZL3b-n.txt`, for the file format. My memory index, which names T979's
`load()` and `clean()` but not what they do. No T979 or T988 script.

## Order

1. Run the recount with my own parse conventions (below). Commit its output.
2. Then read `scripts/t979_run.py` and `scripts/t988_run.py`. Nothing is imported from them.
3. For each step the plan leaves unstated, switch to their convention, list it in the
   unstated-steps table, and rerun. The verdict is judged on this second run.
4. Where their code departs from a step the plan does state, the plan wins and the case is listed.

## Verdict

* supported: all ten counts exact, both R equal to 3 decimals and both p within .01.
* refuted: any one fails under the second run, with a concrete case as file:line.
* undecided: a check cannot run.

## Rule as recomputed

* Files `dl/ivtff/ZL3b-n.txt` and `IT2a-n.txt`. Loci of any P type, on pages with `$L=A` or `$L=B`.
  A line with no words is left out.
* A paragraph opens at `<%>` and closes at `<$>` on the same page.
* Drop the first and last line, then the first and last word of each remaining line. `n` counts the
  remaining lines, including any left with no word. A paragraph needs `n >= 2`.
* Unit = (language, word type) with 10 or more kept tokens in 5 or more paragraphs.
* Position `k/(n-1) - 1/2`. `z = sum of positions / sqrt(sum over paragraphs of (paragraph sum)^2)`.
  A unit whose paragraph sums are all zero is left out. `R = mean z^2`.
* Null: each paragraph's positions change sign with probability 1/2, 10,000 draws, seed
  `Random('1005:ZL3b')` and `Random('1005:IT2a')`. `p = (1 + draws with R* >= R - 1e-9) / 10,001`.
* R is also computed in exact fractions.

## My conventions for the first run

| Step | First-run choice |
|---|---|
| inline comments `<!...>` | removed |
| `<->`, `<~>`, `.`, `,` | word break |
| `[a:b]` | first reading |
| `{...}` | braces removed |
| word with anything outside a-z, such as `?`, `@192;`, `'` | dropped |
| `<%>` while a paragraph is open | the open one is dropped |
| `<$>` with no open paragraph, or a page change | dropped |
| non-P lines between `<%>` and `<$>` | ignored |

## Run

`nice -n 10 python3.14 -I -B scripts/t1005_recount.py DL results/t1005`, standard library only, one
process. Two runs must give byte-identical output.
