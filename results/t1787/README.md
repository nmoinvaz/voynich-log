# T1787: languages with a few free spellings per word

**Verdict: undecided** (issue #1393, rule in `plan.md`). Among 77 languages at 1 to 6 spellings,
one pair matches Currier A (Chamorro-PART with 3) and none matches Currier B (IT2a). ZL3b, which
does not decide, has no match at all.

The gate passed, but only under the plan's reading of one bar. See "What the plan left open".

## Deciding values

A language and n match a section when types are within 10%, one-off share within .03 and link
within 25%, each a median of 5 seeds.

| Section | Types | One-off share | Link | Language and n that match |
|---|---:|---:|---:|---|
| IT2a A | 3228 | .6976 | .0817 | 1 of 462 |
| IT2a B | 2593 | .6788 | .1587 | 0 of 462 |

| Match | Types | One-off share | Link |
|---|---|---|---|
| Chamorro-PART, n 3 | 3278 | .7099 | .0699 |
| Difference from IT2a A | +1.5% (bar 10%) | +.012 (bar .03) | -.012 (bar .020) |

Supported needs a match on both sections. Refuted needs none on either.

## Vocabulary

Chamorro-PART has 2310 types at n 1. The median of all 77 languages is 2093, and 44 of the other
76 are below Chamorro. One language says little about how large a plaintext vocabulary was.

## Controls

| Control | Value | Bar | Passed |
|---|---|---|---|
| Positive: 5 held-out targets | n 3 matches 5, n 1 matches 0 | 5 and 0 | yes |
| Negative: Latin n 1 against IT2a A | no match (types, one-off and link out) | no match | yes |
| Negative: Latin n 1 against IT2a B | no match (one-off and link out) | no match | yes |
| Power: types spread, Latin n 3 | 24 | below 259 | yes |
| Power: one-off spread | .0066 | below .0300 | yes |
| Power: link spread | .0101 | below .0197 | yes |

## Not deciding

| Section | Types | One-off share | Link | Matches |
|---|---:|---:|---:|---:|
| ZL3b A | 3169 | .6889 | .0967 | 0 |
| ZL3b B | 2529 | .6837 | .1692 | 0 |

- ZL3b A misses Chamorro-PART n 3 on the link alone: .027 below, bar .024.
- Italian, outside the 77, matches no section at any n.
- Pairs inside each band, of 462:

| Section | Types and one-off | Types and link | One-off and link |
|---|---:|---:|---:|
| IT2a A | 8 | 17 | 23 |
| IT2a B | 1 | 12 | 22 |

Currier B's one-off share is high for its type count. Only one language and n gets both.

## What the plan left open

**The power bar.** The issue asks for a seed spread "under half its match band". The plan read the
band as the value plus or minus the tolerance, so half the band is the tolerance. This was fixed
before any value.

| Reading | Link spread | Bar | Gate | Verdict |
|---|---:|---:|---|---|
| Plan: below the tolerance | .0101 | .0197 | passed | undecided |
| Other: below half the tolerance | .0101 | .0099 | failed | control-failed |

Neither reading gives supported or refuted.

**The language set.** The 77 are T1776's: T1768's 78 counted languages less Italian. The runner's
brief also described them as the 78 less Latin and Coptic-NT, which the 78 already leave out.
Adding Italian changes no verdict.

**Positive control.** The issue names none. The plan added the held-out recovery, which could only
stop the run.

## Limits

- Spellings are drawn at random and evenly. A scribe who prefers one spelling, or picks it by the
  previous word or the page, is not tested.
- The languages are Bible translations, cut into lines of 9 words.
- The one match rests on one language and 5 seeds. Seed by seed values for it were not kept.

## Commands

Python 3.10 standard library, one process at below-normal priority, from the ledger root.

| Command | Exit codes |
|---|---|
| `scripts/t1787_run.sh gate` | seed 0: 0, seed 1: 0, `cmp`: 0 |
| `scripts/t1787_run.sh score` | seed 0: 0, seed 1: 0, `cmp`: 0 |

`t1768_lib` cannot be imported as is on Python 3.10, because `t286_near_pen.py` uses newer f-string
syntax further down its imports. `t1787_lib.py` stands in for that one module, which only `names()`
needs. Types and one-off share at n 1 equal T1776's for all 77 languages, Italian and all 4
sections.

Commits: plan and scripts 4d246e3d, gate result 531e57d2.
