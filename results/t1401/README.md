# T1401: recount of T179

**Verdict: supported.** All 12 deciding values match: the five type counts, the five shares and the
call for A and for B. F181's five shares match too. No check failed.

| Text | Types (2+ tokens) | With a neighbor |
|---|---:|---:|
| Voynich A | 913 | 99.9% |
| Voynich B | 721 | 99.7% |
| Latin | 1,049 | 58.6% |
| Italian | 822 | 57.7% |
| Greek | 1,249 | 62.2% |

These are judged under the reviewed code's convention, with the committed loader, which keeps brace
letters. The loader that deletes them does not reproduce T179 (steps.csv). Timm and Naibbe were taken
as printed and not recounted.

## Blind pass

blind.csv was committed before any T179 script was opened. Latin and Italian matched at once. The
others did not, each for an unstated step:

| Text | Blind, brace letters kept | Logged |
|---|---:|---:|
| Voynich A | 913 types, 99.8% | 913, 99.9% |
| Voynich B | 739 types, 99.9% | 721, 99.7% |
| Greek | 1,015 types, 49.5% | 1,249, 62.2% |

unstated.csv lists each step and what changing it does.

## What ran

Python 3.14, standard library, `nice -n 10`, from the worktree root. Each was run twice and the
outputs compared with `cmp`.

| Command | Exit | cmp |
|---|---:|---:|
| `python3.14 -I -B scripts/t1401_recount.py ~/Source/voynich-log/dl results/t1401/blind.csv` | 0 | 0 |
| `python3.14 -I -B scripts/t1401_review.py ~/Source/voynich-log/dl results/t1401` | 0 | 0 |
| `python3.14 -I -B scripts/t1401_explore.py ~/Source/voynich-log/dl results/t1401/exploratory.csv` | 0 | 0 |

T179's script was read, not run.

## Text and data slips

1. **The Greek text includes the editor's footnotes** (scripts/t153_odd.py:48, which strips tags but
   keeps their text). About 34% of the Greek tokens counted come from footnotes (exploratory.csv).
   Without them the row is 1,009 types and 59.2%, not 1,249 and 62.2%. The call does not change. The
   report (results/t177_183.md:29) labels the row "Dioscorides (Greek)" and does not say this.
2. **F181 drops the two-token condition** (findings.csv:182): "Nearly every Voynich word type has
   another type one glyph away". T179 counted only types seen twice or more. Over every type the shares
   are 87.3% (A) and 86.3% (B), against 42.3% to 49.5% for the languages (exploratory).

## Limits

- Latin and Italian are one Bible each, Greek one book. The shares describe these files.
- The plan lists what was seen besides the T179 section: the T177 table above it and README.md's notes.
  While looking for the Latin and Italian files, a text search also printed lines of STRUCTURE.md and
  findings.csv on other tasks.
