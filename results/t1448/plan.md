# T1448 plan: independent recount of T110 and T116

Issue #1051. Runner: surface-laptop-4, Python 3.10.0 standard library only, one process at below-normal priority.
Written and committed before any count. Frozen once pushed; later conventions go in the README as fitted.

## What was read before this plan

- Issue body, tasks.csv rows T045, T056, T058, T098, T104, T106, T109 to T111, T113, T116, T1448 and findings F107, F113.
- results/t109_112.md (T110 section), results/t113_116.md (T116 section), results/t045.md, t056.md, t058.md, t101_104.md, t106.md.
- Not read: t109_112.py, t113_116.py, t106_verse.py, t056_edge_lines.py, t045_separators.py, and anything they import.
  Not read either: the T1372 and T1381 recount folders.

## Claims under test

T110 (F107, undecided). Latin and Italian Bible text wrapped at word breaks to ZL3b A and B glyph-per-line widths:

| Text | Lines | Last info | First info | Kept (pairs) |
|---|---:|---:|---:|---:|
| Latin A | 4,486 | 0.2% | 0.2% | 61% (4,345) |
| Italian A | 4,504 | 0.3% | 0.2% | 109% (4,363) |
| Latin B | 3,422 | 0.2% | 0.2% | 47% (3,281) |
| Italian B | 3,428 | 0.2% | 0.2% | 72% (3,288) |

T116 (F113, supported). Kept over 20 wrap seeds: mean / 10th / 90th percentile: Latin A 90/61/106, Italian A 88/69/99, Latin B 85/45/146, Italian B 87/72/105 (percent).

Voynich reference rows (T106): A 1,557 lines, 7.2 words per line, first 2.5%, last 2.1%, kept -9% (1,443 pairs); B 2,467, 9.3, 3.9%, 2.6%, 6% (2,385).

## First reading (the blind pass), built from the reports alone

Voynich lines (ZL3b-n.txt):
- Pages `f<n>r/v` with `$L=A` or `$L=B`; locus lines of type `P` only; drawing gaps (`<->`) split nothing.
- Strip `<!...>` comments, `<%>`, `<$>`, `<~>`, `<->`; `[a:b]` takes the first reading; `@NNN;` is one glyph; words split at `.` and `,`; words with `?` or non-letters (other than `@NNN;`) are dropped.
- Braces `{...}`: toggle `brace=delete` (logged era, before T796) or `brace=keep` (current). Both are run; the logged-era reading is judged if only it reproduces.
- A line is one locus. A paragraph starts at a `<%>` line or the page's first P line; a pair (last word of a line, first word of the next) needs both lines in the same paragraph.
- Glyph count of a line: sum of EVA glyph tokens (`ch`, `sh`, `cth`, `ckh`, `cph`, `cfh` as one, any other letter as one, `@NNN;` as one). Toggle `unit=char` counts every transliteration character.
- Width list = glyph counts of the A (or B) lines.

Edge information (T104 report: share of edge-symbol entropy explained by place in line):
- Words per line are classed first / middle / last. Last-symbol info = I(class; last glyph of the word) / H(last glyph of the word), over all words of the lines; first-symbol info = same with the word's first glyph. Toggle `classes=binary` uses last-or-not (first-or-not for first info).
- Lines of one word are skipped (toggle).

Coupling (T045, T056, T058 reports):
- Pair = (last glyph of a word, first glyph of the next word). Edge MI in bits from the pair counts; excess = MI(real pairs) minus mean MI after shuffling the second members among the same pairs (200 shuffles, seeded).
- Within-line pairs: adjacent words in one line; across-line pairs: last word of a line with the first of the next, same paragraph. T056 equalizes the sample: within pairs are subsampled to the across-pair count (seeded).
- Kept = excess(across) / excess(within), in percent.

Bible text (T056 and T104 reports show Latin 8-word cuts of 3,750 lines = 30,000 words):
- Latin.xml and Italian.xml, `<seg type='verse'>` text in file order, lowercased, words = runs of letters (a-z plus accents? toggle), first 30,000 words.

Wrap (T110 task row: wrapped at word breaks to the Voynich glyph-per-line distribution):
- For each line draw a width W from the Voynich A (or B) width list with `random.Random(seed)`; add words while letters (words joined, no spaces counted) stay at or under W; a line has at least one word. Toggles: space counted, nearest-width break.
- The 20 wrap seeds are 1..20 (T116); the single T110 wrap value is judged against the 20-seed mean and spread.

## Tolerances (fixed now)

Exact rows: Voynich line counts, pair counts, words per line and Voynich first/last info and kept, where no draw is involved (the Voynich within-line sample and shuffles are draws; see below): must match to the last printed digit.

Draw-based rows: `|own - target| <= 4*sqrt(SE_t^2 + SE_o^2) + h`, h = half of the last printed digit (0.5 percentage points for kept and percentiles, 0.05 points for info, 0.5 for line and pair counts).
- Own value for a T110 row (one wrap in the target): mean over my 20 wrap seeds, SE_o = SD/sqrt(20). SE_t = SE_o * sqrt(20 / n_t), n_t = wrap draws the reviewed code ran (1 for T110 unless the code shows otherwise; confirmed after reading it and written in the README).
- T116 mean: SE_o = SD/sqrt(20), SE_t = SE_o (20 wraps in the target).
- T116 10th and 90th percentiles: linear-interpolated percentile; SE_o from 2,000 bootstrap resamples of my 20 values (Random(1448)); SE_t = SE_o.
- Every printed value is a whole percent (kept, percentiles), 0.1 point (info), or an integer (counts).
- No p or share sits at 0 or 1 or at a floor, so the pooled-p rule is not used.
- Seed spread of the sampled parts (shuffles, within-line subsample) is folded into the 20 seeds: each wrap seed also fixes its own shuffle and subsample seeds.

## Deciding rows and calls

Deciding: T110 last info (4 rows), T110 kept (4 rows), T116 mean, 10th and 90th percentile (12 rows). Reported, not deciding: first info, wrapped line and pair counts, all Voynich reference rows (gate for the widths; a failure there is flagged).

Calls:
- T116 follows if all four of my means are at or over 80% (layout ruled out).
- T110 follows if all four of my last infos are under 0.5% and my 20-seed kept values for at least one text fall both at or under 50% and at or over 80% (so one wrap cannot decide, as logged: undecided). Where the literal rule (explains if kept <= 50% or last >= 1.0%; ruled out if kept >= 80% and last < 0.5%) and the logged call differ, report both.

Verdict: supported if every deciding value matches and both calls follow; refuted if one fails under that reading, with its file:line case; undecided if a check cannot run.

## Outputs

`scripts/t1448_recount.py DL OUT` (and `t1448_compare.py`), `results/t1448/{plan.md,checks.csv,unstated.csv,README.md}` plus raw counts. Two runs byte-identical.
