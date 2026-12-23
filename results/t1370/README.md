# T1370: recount of T192

Verdict: **supported**. All 24 deciding values match exactly, and neither language is variant-like. No check fails.

The committed loader (brace letters kept) reproduces the logged values. The older loader that deletes `{...}` reproduces none of the 22 printed values, so T192 did not use it: that fix (T155) came before T192. The issue's fallback to the older loader does not apply.

The blind first pass did not reproduce the counts (for example A p,f words 300 against 201, t,k words 461 against 338). The match rests on the conventions read from the reviewed code afterwards.

## Values

| Language | Case | Words | Known | T192 | Recount | Braces deleted |
|---|---|---:|---:|---:|---:|---:|
| A | p,f to t,k | 201 | 112 | 55.7% | 55.7% | 57.4% |
| A | p,f to k,t | 201 | 110 | 54.7% | 54.7% | 56.4% |
| A | t,k arbitrary swap | 338 | 207 | 61.2% | 61.2% | 63.8% |
| A | t,k unchanged | 338 | 210 | 62.1% | 62.1% | 63.8% |
| B | p,f to t,k | 590 | 334 | 56.6% | 56.6% | 58.0% |
| B | p,f to k,t | 590 | 341 | 57.8% | 57.8% | 58.9% |
| B | t,k arbitrary swap | 1636 | 1198 | 73.2% | 73.2% | 73.4% |
| B | t,k unchanged | 1636 | 1269 | 77.6% | 77.6% | 77.9% |

## What ran

Python 3.14, `-I -B`, nice 10, one process. Input: dl/ivtff/ZL3b-n.txt.

| Command | Output | Exit |
|---|---|---:|
| scripts/t1370_count.py (blind, before reading the code) | blind.csv | 0 |
| scripts/t1370_check.py, run twice | checks.csv, rows.csv, unstated.csv, identical by cmp | 0, 0 |

## Unstated steps

Neither the report section nor the task row states these. The reviewed convention is used for the verdict. The last column counts the deciding values (of 24) that fail when that step alone is changed; unstated.csv gives the values.

| Step | Reviewed convention | Failing if changed |
|---|---|---:|
| Glyph units | ch, sh, cth, ckh, cph, cfh are one glyph each, so bench gallows neither count nor swap | 22 |
| First word of a first line | Left out (scripts/t184_192.py:158) | 22 |
| Known-word lexicon | Types on non-first paragraph lines of the same language | 14 |
| Brace letters | Kept | 22 |
| fRos pages | Left out by the page pattern | 9 |
| Arbitrary swap | t to k and k to t at once (scripts/t184_192.py:162) | 4 |
| Paragraph start | `<%>`, an `@` locator or a page change (scripts/t130_133.py:18) | 3 |
| Lines with no readable word | Dropped before paragraphs are built | 0 |
| Positions swapped | Every occurrence, the first glyph included | 0 |

## Text slips

- results/t184_192.md:70 and :74 say "swapped t to k (arbitrary)". The code swaps t to k and k to t (scripts/t184_192.py:162; the label is printed at line 164). The task row (tasks.csv:193) has it right. A one-way swap would give 64.5% (A) and 78.8% (B).
- tasks.csv:193 and results/t184_192.md:64-75 speak of first-line words. The code leaves out the first word of each first line, which neither says.

## Not covered

This recount checks T192's counts and its call under its own rule. It reads and decodes nothing.
