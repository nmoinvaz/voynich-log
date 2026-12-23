# T1005 · Does an independent recount reproduce T988's paragraph lean?

**Supported.** All ten counts reproduce exactly, R matches to 3 decimals and p is within .01, once
words are read the way the reviewed code reads them. On my own first reading of the unstated parse
steps, the word, unit and R cells did not match.

[Plan](plan.md) · [Checks](checks.csv) · [First run](first.json) · [Judged run](judged.json) ·
[One step at a time](steps.json) · [Log](run.log)

## Result

| Measure | T988 ZL3b | Recount ZL3b | T988 IT2a | Recount IT2a |
|---|---:|---:|---:|---:|
| paragraphs | 491 | 491 | 492 | 492 |
| kept lines | 2,441 | 2,441 | 2,408 | 2,408 |
| kept words | 16,751 | 16,751 | 16,142 | 16,142 |
| units | 284 | 284 | 285 | 285 |
| unit tokens | 10,696 | 10,696 | 10,178 | 10,178 |
| R | 1.121 | 1.121 | 1.101 | 1.101 |
| p, paragraph flips | .067 | .062 | .103 | .101 |

The p values use my own seeds, `1005:ZL3b` and `1005:IT2a`, with 10,000 draws.

## Unstated steps

The plan names T979's `clean()` and `load()` without saying what they do. My first choices differed
in four places. The first three rows changed the numbers. The empty-line rule changed nothing.

| Step | Convention judged (reviewed code) | My first choice |
|---|---|---|
| word with `?` | kept as a word | dropped |
| word with `@nnn;` | kept as a word | dropped |
| apostrophe | stripped, word kept | word dropped |
| comma, an uncertain space | splits the word | same |
| `[a:b]` | first reading | same |
| `<->`, `<~>` | word break | same |
| `{...}` | braces removed | same |
| line with no words | left out with its `<%>` or `<$>` | left out, marks kept |
| `<%>` while a paragraph is open | open one dropped | same |
| file encoding | latin-1 (files are pure ASCII) | ASCII |

No unit is a word with `?`, `@` or any other sign outside a to z. Those words matter because they
take a line's first or last place, or add to a line's kept words.

## First run

My choices for `[a:b]`, commas and word breaks matched the code. Keeping only a to z words did not:

| Measure | ZL3b claimed | ZL3b first run | IT2a claimed | IT2a first run |
|---|---:|---:|---:|---:|
| kept words | 16,751 | 16,597 | 16,142 | 16,103 |
| units | 284 | 283 | 285 | 284 |
| unit tokens | 10,696 | 10,640 | 10,178 | 10,160 |
| R | 1.121 | 1.119 | 1.101 | 1.104 |
| p | .067 | .068 | .103 | .096 |

145 ZL3b lines and 37 IT2a lines differ, each listed in `checks.csv`. The first is
`ZL3b-n.txt:39`, where `d?n` is kept by the reviewed code and was dropped by me.

## One step changed at a time

Each row changes one step from the judged convention. IT2a moves only with `?`.

| Change | ZL3b words | ZL3b units | ZL3b R | ZL3b p |
|---|---:|---:|---:|---:|
| none | 16,751 | 284 | 1.121 | .062 |
| word with `?` dropped | 16,697 | 284 | 1.118 | .068 |
| word with `@nnn;` dropped | 16,702 | 284 | 1.118 | .067 |
| word with an apostrophe dropped | 16,700 | 283 | 1.127 | .055 |
| comma joins the two halves | 15,254 | 258 | 1.168 | .022 |
| second reading of `[a:b]` | 16,751 | 285 | 1.130 | .053 |
| empty line keeps its marks | 16,751 | 284 | 1.121 | .062 |

With `?` dropped, IT2a gives 16,103 words, 284 units, R 1.104 and p .096.

No variant takes p to .01 or below. ZL3b is most sensitive to how commas are read.

## Limits

* This checks T988's manuscript cells only. The gate, the controls and the planted 5th percentile
  (1.203 and 1.204) were not rerun, so its "refuted" still rests on its own gate.
* The counts do not follow from the plan's text alone. They need `clean()` from the code.

## Checks

* `plan.md` was committed before any count, and the first run before either script was read.
* Nothing is imported from T979 or T988. Standard library only, one process at `nice -n 10`.
* Two runs gave byte-identical JSON, CSV and log. `first.json` matches the committed first run.
* R was computed in exact fractions. The mean R over the draws is within .001 of 1, as the null requires.

## Run

```
nice -n 10 python3.14 -I -B scripts/t1005_recount.py DL results/t1005 > results/t1005/run.log
```
