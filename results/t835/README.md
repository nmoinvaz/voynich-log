# T835: do B's once-only words come in clumps on a line?

**Control-failed, so no answer.** One of 200 unplanted ZL copies met the supported rule, and the gate
allows none. That bar was set wrong: a sound test breaks it in 59% of runs over the two readings. No
real same-line count was made.

![Gate and placebo results against the rule's bar](t835.svg)

## Gate, on shuffled copies

| Arm | Bar | ZL supported | IT2a supported | ZL mean R | IT2a mean R | Result |
|---|---|---:|---:|---:|---:|---|
| 6% of once-only words moved beside another | at least 18 of 20 | 18 | 20 | +10.0% | +10.2% | pass |
| nothing planted | 0 of 200 | 1 | 0 | +0.1% | -0.1% | **fail (ZL)** |
| nothing planted, p <= .005 | at most 5 of 200 | 2 | 0 | | | pass |
| length lean only | 0 of 20 | 0 | 0 | +0.4% | +0.7% | pass |

The length arm put .69 of length variance between lines in both readings, against .16 and .17 shuffled.

## Why it failed

The supported rule was run on 200,000 more shuffles per reading (`chance.json`).

| Reading | Shuffles that are supported | Expected in 200 copies | Chance of 1 or more in 200 |
|---|---:|---:|---:|
| ZL | 0.20% | 0.40 | 33% |
| IT2a | 0.25% | 0.50 | 39% |
| either | | | 59% |

The unplanted copies behave as chance says. Mean R is near zero and 2 and 0 of 200 reach p <= .005.

## Placebo, real words paired across pages

A line against the same-numbered line of the next B page.

| Reading | X | Shuffle mean | R | p |
|---|---:|---:|---:|---:|
| ZL | 2,765 | 2,654.7 | +4.2% | .018 |
| IT2a | 2,628 | 2,551.4 | +3.0% | .050 |

It is quiet by the rule (p above .005), but both readings lean the same way. The cells hold the page and
not the line's place on it, which is the likely cause. That was not checked.

## Counts and code check

| Reading | B words | Once-only | Once-only that can move | Once-only that do not split |
|---|---:|---:|---:|---:|
| ZL | 23,128 | 2,913 | 2,280 | 1,465 |
| IT2a | 22,797 | 2,855 | 2,294 | 1,585 |

The hand-made page gives X 4, Xu 3 and 2 one-edit pairs, by two separate counts. The made-up texts get
the expected verdicts: clumps supported, no plant and adjacent-only pairs refuted, clumps of split words
alone undecided.

## Read it with these

- **The planted arm passes ZL with no room:** 18 of 20 against a bar of 18.
- **The amended test is a new task.** The bar was not changed here. No real same-line count has been
  seen, so a test with new seeds is still fair.

## Files

| File | What it is |
|---|---|
| plan.md | rule and fills, committed before the gate |
| fixture.json, gate.json, placebo.json | outputs, each rerun byte-identical |
| chance.json | chance rate of the plain arm, added after the gate, rerun byte-identical |
| t835.svg | the graph |

Run `scripts/t835_run.sh fixture|gate|placebo`, `scripts/t835_chance.py IVTFF_DIR OUTDIR`, then
`scripts/t835_graph.py`. The gate takes about 3 minutes on three workers. The `score` step refuses to
run on this gate.
