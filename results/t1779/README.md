# T1779: does an interior merge of the same size also raise the word link?

**Verdict: control-failed** (issue #1385, rule in `plan.md`). None of the three interior merges
removes 60 to 65% of IT2a types. The most is 42.6%. No interior link value was computed, so the
question stays open.

## Deciding values

| Merge | Types removed, A | Types removed, B | Bar | Met |
|---|---:|---:|---|---|
| (a) drop the second glyph | 25.62% | 25.68% | 60 to 65% | no |
| (b) drop the second-to-last glyph | 20.66% | 21.91% | 60 to 65% | no |
| (c) map interior glyphs to 3 classes | 42.57% | 41.53% | 60 to 65% | no |
| T1776's edge and twin merge, for reference | 63.17% | 60.05% | 60 to 65% | yes |

Types go from 3228 (A) and 2593 (B), on the first 11,000 tokens of each section.

The other two gate items, the edge G reproduction and the seed spread, were not run. So there is no
score and no graph.

## What a follow-up can match (post hoc, counts only)

| Side | Merge | Removed, A | Removed, B |
|---|---|---:|---:|
| interior | drop the second and second-to-last glyphs | 44.6% | 45.1% |
| interior | 3 classes, then collapse equal neighbors | 67.7% | 68.0% |
| interior | one class for every interior glyph | 74.2% | 75.4% |
| interior | drop every interior glyph | 92.6% | 92.4% |
| edge | twin step only | 14.8% | 17.4% |
| edge | drop the first glyph | 38.4% | 35.3% |
| edge | drop the last glyph | 25.2% | 19.1% |
| edge | drop both ends | 55.8% | 50.4% |

- No merge listed here removes 60 to 65% in both sections.
- Some interior merges remove more than the range. Applying one to only part of the word types
  would bring it down to the range.
- T1776's merge is not purely an edge merge. Dropping both ends removes 56% and 50%. Its twin step,
  which also collapses doubled glyphs inside words, supplies the rest.

## What the plan got wrong

The issue expected one of three light merges to remove as much as the edge and twin merge. Each
removes far less. The plan followed the rule and stopped.

## Commands

Python 3.14 standard library, one process at `nice -n 10`, from the ledger root. Solver built at
73d38a1c (not called).

| Command | Exit codes |
|---|---|
| `scripts/t1779_run.sh count` | seed 0: 2, seed 1: 2 (no merge in range), `cmp`: 0 |
| `scripts/t1779_run.sh posthoc` | seed 0: 0, seed 1: 0, `cmp`: 0 |

Commit of the plan, pushed before any count: 6d518176.

## Recommended tasks

- **Does a thinned interior merge of matched size raise the link?** Why: T1779 could not match type
  removal. How: "3 classes, then collapse equal neighbors", applied to a seeded share of word types
  so that it removes 60 to 65% in IT2a A and B, over 5 seeds. Accept: the edges are special if
  interior G is below 1.3 and at least .3 below the edge G in every seed and section; refuted if it
  is at least the edge G minus .1. Depends on: T1776.
