# T1796: languages with one main spelling per word

**Verdict: supported** (issue #1404, rule in `plan.md`). One language of 77, Chamorro-PART, matches
both Currier A and B, at different settings: a main-spelling share of .5 for A, and of .7 or .9 for
B. No single setting matches both, and no other language matches either section at any setting.

The verdict rests on one text. Without Chamorro-PART the same rule reads refuted.

## Deciding values

A language setting matches a section when types are within 10%, one-off share within .03 and link
within 25%, each a median of 5 seeds.

| Section | Setting | Value | Types | One-off share | Link | Matches |
|---|---|---|---:|---:|---:|---|
| IT2a A | | section | 3228 | .6976 | .0817 | |
| IT2a A | | bar | ± 322.8 | ± .0300 | ± .0204 | |
| IT2a A | p .5, n 3 | Chamorro-PART | 3230 (+2) | .7109 (+.0133) | .0835 (+.0019) | yes |
| IT2a B | | section | 2593 | .6788 | .1587 | |
| IT2a B | | bar | ± 259.3 | ± .0300 | ± .0397 | |
| IT2a B | p .7, n 2 | Chamorro-PART | 2835 (+242) | .6857 (+.0070) | .1449 (-.0138) | yes |
| IT2a B | p .9, n 6 | Chamorro-PART | 2782 (+189) | .6880 (+.0092) | .1980 (+.0393) | yes |

| Section | Language settings matched, of 924 | Languages |
|---|---:|---:|
| IT2a A | 1 | 1 |
| IT2a B | 2 | 1 |

![Chamorro-PART at the 12 settings against the A and B bands](chamorro.svg)

## Gate, on Latin, run before any other value

| Control | Value | Bar | Passed |
|---|---:|---:|---|
| Positive: 5 targets, Latin p .7 n 4 matches | 5 | 5 | yes |
| Negative: targets matched by Latin as written | 0 | 0 | yes |
| Power: types spread | 57 | below 407.3 | yes |
| Power: one-off spread | .0074 | below .0300 | yes |
| Power: link spread | .0170 | below .0305 | yes |

The other two power tolerances in `plan.md` also pass: link .0323 around the first target, .0197
from the narrower of A and B. All 12 settings agree with the forecast's table.

## Not deciding

| Quantity | Value |
|---|---|
| T1787, even spellings, matches on A and B | 1 of 462, 0 of 462 |
| T1796, uneven spellings, matches on A and B | 1 of 924, 2 of 924 |
| Languages matching A and B, IT2a | 1 (Chamorro-PART) |
| Language settings matching A and B at once, IT2a | 0 |
| ZL3b matches on A and B | 4 of 924, 1 of 924 |
| ZL3b verdict under the same rule | supported, Chamorro-PART alone |
| Italian, outside the 77 | matches no section |

Every match, per section and setting, is listed in `score.md`.

## Seed by seed (after the verdict, not deciding)

From `margins.md`, the number of the 5 seeds that match on their own.

| Section | Setting | Seeds matching | Closest to its bar, median |
|---|---|---:|---|
| IT2a A | p .5, n 3 | 5 of 5 | one-off share, .0133 of .0300 |
| IT2a B | p .7, n 2 | 5 of 5 | types, 242 of 259.3 |
| IT2a B | p .9, n 6 | 3 of 5 | link, .0393 of .0397 |

## What the issue and plan got wrong

**A match does not name a main-spelling share.** The issue says the bands do not separate n at one
p, "so a match names a main-spelling share". On Chamorro-PART, B is matched at p .7 (n 2) and at
p .9 (n 6). The forecast already had p .5, n 2 matching 2 of 5 Latin targets drawn at p .7.

**Forecast check.** The runner's brief asked for the forecast's Latin values at seed 1787. The
forecast publishes medians over 5 seeds only, so the gate asserts its median row at p .7, n 4 (4106,
.6740, .1270). `plan.md` fixed this before the run. Seed 1787 alone gives 4106, .6775, .1241.

## Limits

- The rule asks whether any match exists among 1,848 section and language settings. It sets no null
  for how often a text matches by chance.
- One language carries the verdict, the same one that alone matched A in T1787. Why it does was not
  tested. Its file holds no apostrophes, so the loader's word splitting does not make its short
  words.
- Variants are drawn at random for each token. A scribe who picks a spelling by the previous word or
  the page is not tested.
- A and B need different shares, so "one language for the whole book" assumes the scribes' spelling
  habit differed between them.
- The languages are Bible translations, cut into lines of 9 words.

## Commands

Python 3.14 standard library, at nice 10, from the ledger root. `scripts/t1787_lib.py` is unchanged
from 41cafb62.

| Command | Exit codes |
|---|---|
| `scripts/t1796_run.sh gate` | seed 0: 0, seed 1: 0, `cmp`: 0 |
| `scripts/t1796_run.sh score` | seed 0: 0, seed 1: 0, `cmp`: 0 |
| `python3.14 -B -s scripts/t1796_margins.py` | 0 |
| `python3.14 -B -s scripts/t1796_graph.py` | 0 |

Commits: plan and scripts 2dd56cdd, gate result 75ce7c80, scores 89694629, graph and margins
072b4738.
