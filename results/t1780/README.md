# T1780: does a thinned interior merge of matched size raise the word link as much?

**Verdict: undecided** (issue #1386, rule in `plan.md`). The sections disagree. In Currier B the
interior merge raises the link as much as the edge merge. In Currier A it raises it less, by a gap of
.34 to .45. No interior G is below 1.3, so "much less" holds in neither section.

![G against types removed, by section](t1780.svg)

G is the link after a merge divided by the link before. The link is the mutual information between
neighbor words in a line, minus its shuffled value.

## Deciding values, IT2a

| | Currier A | Currier B | Bar |
|---|---:|---:|---|
| Types removed, both merges | 63.17% | 60.05% | 60 to 65% |
| Edge G | 1.926 | 1.641 | |
| Interior G, 5 pick seeds | 1.479 to 1.588 | 1.637 to 1.687 | |
| Seeds with interior G below 1.3 | 0 of 5 | 0 of 5 | supported needs all |
| Edge minus interior | +.338 to +.447 | -.046 to +.004 | supported needs at least .3 |
| Seeds with interior G at least edge G minus .1 | 0 of 5 | 5 of 5 | refuted needs all |

## Gate

| Item | Value | Bar | Met |
|---|---|---|---|
| An s exists | s .944 to .947 (A), .899 to .909 (B) | every seed and section | yes |
| T1776's edge G reproduces | 1.9261 (A), 1.6408 (B) | within .02 of 1.926, 1.641 | yes |
| Interior G spread over pick seeds | .109 (A), .050 (B) | below .3 | yes |

## Not deciding

A pair without thinning, on IT2a:

| Merge | Removed A | G, A | Removed B | G, B |
|---|---:|---:|---:|---:|
| drop the first glyph (edge) | 38.4% | 1.721 | 35.3% | 1.356 |
| 3 interior classes (interior) | 42.6% | 1.309 | 41.5% | 1.351 |

ZL3b, each merge matched to ZL3b's own edge merge:

| Section | Types removed | Edge G | Interior G, 5 seeds | Edge minus interior |
|---|---:|---:|---:|---:|
| A | 62.92% | 1.699 | 1.453 to 1.559 | +.140 to +.247 |
| B | 59.04% | 1.493 | 1.487 to 1.579 | -.086 to +.006 |

In ZL3b A the gap stays under .3.

## Reading the result (post hoc)

- An interior merge of the same size raises the link by 48 to 59% in A and 64 to 69% in B. The edge
  merge raises it by 93% and 64%. A large gain does not need the edge glyphs.
- This does not show that removing types raises the link by itself. Both merges follow the word's
  structure. A random merge of the same size would test that.
- The two merges share a part: both map `sh` to `ch` and collapse some repeats inside words.
- Equal type counts are not equal merges. After merging, one-off types are 59 to 61% under the edge
  merge and 48 to 51% under the interior merge.

## What the plan got wrong

Nothing that changes a value. In ZL3b B the edge merge removes 59.04%, just under the range. ZL3b
does not decide.

## Commands

Python 3.14 standard library, one process at `nice -n 10`, from the ledger root. Solver built at
73d38a1c (not called).

| Command | Exit codes |
|---|---|
| `scripts/t1780_run.sh count` | seed 0: 0, seed 1: 0, `cmp`: 0 |
| `scripts/t1780_run.sh gate` | seed 0: 0, seed 1: 0, `cmp`: 0 |
| `scripts/t1780_run.sh score` | seed 0: 0, seed 1: 0, `cmp`: 0 |
| `python3.14 -B -s scripts/t1780_graph.py` | 0 |

| Commit | What |
|---|---|
| 80b391fc | plan and scripts, before any thinned count or link value |
| 57bfda7a | type counts and s, before any link value |
| 7eb685a5 | gate, before the score |

## Recommended tasks

- **Does a random merge of the same size raise the link?** Why: the source question, whether removing
  that many types is enough, is still untested. How: shuffle the edge merge's merged forms over word
  types, keeping the class sizes, 5 seeds, IT2a A and B. Accept: removal alone explains the gain if G
  is at least the edge G minus .1 in every seed and section; it does not if G is below 1.1 in every
  seed and section. Depends on: T1776.
