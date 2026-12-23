# T1411: independent recount of T090 and T091

**Verdict: supported.** All 19 deciding values match under the loader as it ran when the tasks were
logged (letters inside `{...}` deleted). Both calls follow: refuted and refuted. The 12 diagnostic
example rows also match.

| Value | Logged | Recount | Braces kept | Blind pass |
|---|---:|---:|---:|---:|
| A -m tokens | 167 | 167 | 167 | 171 |
| A share, baseline | 68%, 65% | 68%, 65% | 68%, 65% | 70%, 65% |
| B -m tokens | 438 | 438 | 437 | 441 |
| B share, baseline | 74%, 80% | 74%, 80% | 74%, 80% | 76%, 79% |
| Baseline tokens A, B | 2,944, 5,013 | 2,944, 5,013 | 2,935, 5,008 | 3,646, 5,985 |
| T091 pages | 73 | 73 | 73 | 75 |
| Spearman m-in, m-words, in-words | +.15, +.42, +.07 | +.15, +.42, +.07 | +.14, +.42, +.06 | +.16, +.45, +.06 |
| Partial rho | +.13 | +.13 | +.13 | +.15 |
| p | .854 | .851 | .856 | .901 |

The blind column uses the brace-keeping loader. Its calls are the same.

## Loader

The committed `scripts/vx.py:37` keeps brace letters. Under it five deciding values differ:

| Value | File and line | Logged | Braces kept |
|---|---|---:|---:|
| A baseline tokens | results/t090.md:1 | 2,944 | 2,935 |
| B -m tokens | results/t090.md:3 | 438 | 437 |
| B baseline tokens | results/t090.md:3 | 5,013 | 5,008 |
| Spearman m-in | results/t091.md:4 | +.15 | +.14 |
| Spearman in-words | results/t091.md:6 | +.07 | +.06 |

The p value, .856, stays within tolerance. Neither call moves. T796 did not rerun T090 or T091, so F087 and F088 carry no current-reader
note.

## Runs

Python 3.14, standard library, one process at `nice -n 10`. ZL3b sha256 begins `bf5b6d4a`.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1411_recount.py ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt <scratch>/blind.json` (twice) | 0 |
| `cmp` of the two blind outputs | 0 |
| `python3.14 -I -B scripts/t1411_check.py ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt results/t1411` | 0 |
| the same into `<scratch>` | 0 |
| `cmp` of both `checks.csv` and `variants.json` | 0 |

Order of work: `plan.md` pushed (ab85bb05), blind pass pushed (4ebc5690), then the reviewed code was
read. The reviewed scripts were not run or imported.

## Unstated steps

See `unstated.csv`; `variants.json` holds each alternative in full. No single alternative changes a
call.

## Text slips

1. The T090 row (`tasks.csv:91`) lists four endings. `scripts/t090_m_short.py:10` adds `aiiin`, and
   the examples at `results/t090.md:2` and `:4` show it.
2. `results/t091.md:1` says "B pages with >= 10 lines: 73". The code counts only lines of 3 or more
   words (`scripts/t091_page_tradeoff.py:17`). Counting all lines gives 74 pages.
3. Neither report nor row says that T090 also drops lines under 3 words and leaves the first word
   out of "mid-line" (`scripts/t090_m_short.py:18-19`).
4. `results/t091.md:4-7` reports Spearman values, but tied shares are ranked by page order, not
   averaged (`scripts/t063_two_processes.py:12-15`). Averaged ties give partial +.14, p .87.
5. F087 (`findings.csv:88`) says the test "cannot tell" and records "refuted". A baseline of 65% to
   80% would need shares of 80% to 95% to pass, so the failure says little about the hypothesis.
