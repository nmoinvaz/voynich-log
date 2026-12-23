# T1400: independent recount of T190 and T195

**Verdict: supported.** Under the reviewed code's conventions for the unstated steps, all nine
deciding rows pass and both calls follow. The blind reading, fixed before the code was opened,
gave both calls and every draw-based value, but not the paragraph count or the two first-line
shares.

The text and the code disagree on the null. The task row states a within-page shuffle of line
labels. The code draws a random line of each paragraph. The judged rows use the stated shuffle,
and the code's draw passes them too.

## Deciding rows

| Row | Quantity | Logged | Judged | Code as run | Blind |
|---|---|---:|---:|---:|---:|
| D1 | paragraphs | 711 | 711 | 711 | **740** |
| D2 | T190 odd share, first lines | 6.6% | 6.55% | 6.55% | **6.44%** |
| D3 | T190 random line | 4.8% | 4.85% | 4.83% | 4.77% |
| D4 | T190 p | 0.002 | 0.002 | 0.002 | 0.002 |
| D5 | T190 p < 0.01 | yes | yes | yes | yes |
| D6 | T195 odd share, first lines | 5.1% | 5.06% | 5.06% | **4.95%** |
| D7 | T195 random line | 4.3% | 4.37% | 4.34% | 4.29% |
| D8 | T195 p | 0.004 | 0.004 | 0.004 | 0.006 |
| D9 | T195 p < 0.01 | yes | yes | yes | yes |

- Judged: 388/5,923 (T190) and 244/4,823 (T195). Other lines, first word excluded: 4.39% and
  4.24%. The reviewed code never computes these.
- D2 has a thin margin. 6.5507% prints as 6.6%, and one odd word fewer would print 6.5%.
- 10,000 draws: T190 p 0.0001 (0 hits), T195 p 0.0024. Seeds 2 and 3 give T195 p 0.008 and 0.006.

## Unstated steps

The report and task rows leave these open. Each takes the code's convention. "Alone" is the
judged reading with only that step changed (checks.csv).

| Step | Code's convention | Where | Alone |
|---|---|---|---|
| Top 5% cut | `sorted(scores)[int(.95 N)]` = 1.54, `>=`, all tokens, both languages; 1,737 of 34,190 odd | t184_192.py:125, t193_200.py:54 | 1,709th largest (1.55) or `>`: 6.4%, 5.0%. Per language: 6.7%, 5.2%. D2 and D6 fail |
| Pages | Currier A and B, `f<n>r/v` names (no fRos) | t130_133.py:13, anomaly_map.py:36 | part of the blind reading |
| Paragraph start | `<%>` or an `@` locus marker | t130_133.py:18 | `<%>` only: 709, 6.5%. D1, D2 fail |
| Words | commas split, braces keep letters, `[a:b]` takes a, a-z only | t130_133.py:17-20 | braces deleted: 6.2%, 4.9%. Commas joining: 5.9%, 4.6% |
| Paragraph over pages | a page with no start continues the last one | t184_192.py:128 | no change |
| One-line paragraphs | dropped | t184_192.py:130 | kept: 712, 6.5%, 5.0%. D1, D2, D6 fail |
| p and f | removed after the first word, cut not recomputed | t193_200.py:54-58 | cut recomputed: T195 5.5%, null 4.8%. D6, D7 fail |
| Scores | the map's values, rounded to 2 decimals | anomaly_map.py:90 | 28 tokens equal the cut |
| Shuffle pool | not in the code; own choice: lines of the kept paragraphs | | all lines of the page: all rows pass |

The T190 row says "anomaly map data" and names no path. artifact/data.json is the only such file,
so it was read as named. It was committed on 2026-12-19, a day after T190, and reproduces the
logged values.

## Disagreements with the text

1. Null: t184_192.py:133 and t193_200.py:62 use `rnd.randrange(len(p))` over paragraphs, seed 3.
   tasks.csv:191 says within-page shuffle of line labels. F192 and F197 say "a random line".
2. tasks.csv:191 says "first lines vs other lines". The code compares first lines with a random
   line of the same paragraph, which may be the first line.

## How independent

- plan.md was pushed at a69d64f8 and the blind counts (blind.json) at f6f7bc7a, both before any
  reviewed script or its imports were opened.
- t1400_recount.py imports nothing from them. Scores come from the anomaly map, as the issue asks.
- The judged conventions were taken from the code after the blind pass, so the match in digits
  does not confirm those choices. The blind column is the independent reading.
- My ZL3b rebuild under those conventions gives the map's 4,023 lines with no difference.
- t1400_reviewed.py then ran the reviewed `t190` and `t195` functions alone. `code_as_run`
  matches their shares, means and p values (reviewed_run.txt).

## Files and rerun

From the repository root, one process, about 4 minutes. Python 3.10.0.

```sh
python3 -I -B scripts/t1400_recount.py DL/ivtff results/t1400/recount.json > results/t1400/recount.txt
python3 -I -B scripts/t1400_compare.py results/t1400/recount.json results/t1400/checks.csv
python3 -I -B scripts/t1400_reviewed.py results/t1400/recount.json > results/t1400/reviewed_run.txt
```

- checks.csv: every reading by row, with the target's file:line. Only `judged` decides.
- The compare script asserts that a wrong target fails each draw, share and count row.
- A second run gave byte-identical recount.json, recount.txt and checks.csv.
