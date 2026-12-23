# T1366: independent recount of T191 (F193)

**Verdict: supported.** Under the reviewed code's convention for the steps the report leaves open,
all 18 rows in checks.csv pass. Neither A nor B shows a gradient, so F193's "refuted" follows.

| Language | Paragraphs | Line 2 | Lines 3+ | Difference | p (T191) | p (recount) |
|---|---:|---:|---:|---:|---:|---:|
| A | 207 | 4.02 | 4.02 | -0.00 | 0.689 | 0.689 |
| B | 285 | 4.45 | 4.46 | -0.01 | 0.772 | 0.772 |

With the recount's own seed (1366) under the same parse, p is 0.671 and 0.777, also in tolerance.

## Blind pass

Counts were pushed before T191's code was read (blind.csv). A matched on every row. B failed
these:

| Row | T191 | Blind | Where |
|---|---:|---:|---|
| paragraphs | 285 | 284 | results/t184_192.md:62 |
| line 2 mean | 4.45 | 4.46 | results/t184_192.md:62, findings.csv:194 |
| difference | -0.01 | -0.00 | results/t184_192.md:62 |

The blind call was the same: no gradient in A or B.

## Unstated steps

The report section is a table with no method text. The task row does not define a paragraph, a word
or a glyph. unstated.csv gives each step added alone to the blind parse and removed alone from the
judged one.

| Step | Reviewed convention | Effect on B |
|---|---|---|
| bounds | a paragraph starts at `<%>`, an `@` locus or a new page; `<$>` is ignored | alone, 286 paragraphs; means unchanged at 2 decimals |
| pages | only ids like `f1r` are read, so fRos is skipped | alone, 283 paragraphs |
| letters | a word not wholly a-z is dropped before the line-first word; an empty line is not a line | line 2 from 4.4565 to 4.4538, which prints as 4.45 |
| tilde | `<~>` does not break a word | lines 3+ from 4.4574 to 4.4598 |
| seed | `random.Random(5)` | p matches to 3 decimals |

The printed -0.01 needs letters and tilde together. The difference is then -0.0054, just past the
rounding edge at -0.005.

No step changes the call.

## What the B paragraph count holds

285 is 284 from the blind pass, less one paragraph on fRos, plus two stacks of `@Pb` lines,
f84v.42 to f84v.45 and f84v.46 to f84v.51. Their lines are single words, which are the excluded
line-first word, except f84v.48 (`dair,oldy`). So the two stacks add one word, `oldy`, to the
means. The bounds rule also cuts f84r.36 from f84r.37 to f84r.46.

## Text slips

None found in T191's report section, task row or F193. scripts/t184_192.py reads
voynich_20261028/data/ZL3b-n.txt, which is not in this repo. The copy in voynich-research is
byte-identical to dl/ivtff/ZL3b-n.txt.

## Independence

- Before the blind push, the only T191 sources read were the report section, the task row and F193,
  plus the issue and the brief.
- In T1352 and T1360 the runner read t201_205.py, t156_161.py, t162_169.py and vx.py. T191's
  script imports t156_161.py (its paragraph builder) and vx.py (its glyph split). The blind parse
  differs from that builder.
- The blind commit was amended once. An edit had deleted a line of the script and the broken file
  was committed. The amend came before any T191 code was read.
- t1366_recount.py got a `__main__` guard afterwards so that t1366_judged.py can load it. Its
  output still matches blind.csv.

## Commands

All from the worktree root, python3.14 -I -B at nice 10.

| Command | Exit |
|---|---:|
| `scripts/t1366_recount.py 1000 > results/t1366/blind.csv` | 0 |
| the same again, `cmp` against blind.csv | 0 |
| `scripts/t1366_judged.py > results/t1366/judged.txt` | 0 |
| the same again, `cmp` of judged.txt, checks.csv and unstated.csv | 0 |

The issue names surface-laptop-4 and Python 3.10. The coordinator moved the task to the macmini.
