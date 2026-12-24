# T1612: is the line drift a habit of the B scribes or a rule of the script?

Measure only. IT2a decides; ZL3b is exploratory. Rule and choices: `plan.md` (written before any
position was computed; not changed).

## Verdict

**Undecided** (IT2a, deciding; ZL3b, exploratory, gives the same).

Only ch/sh has the 5 twin pairs the rule needs in A (7 pairs). o/qo has 2 and t/k has 1, so those two
pairs are undecided and A's D for them was never computed. One decidable pair cannot reach the
"at least 2 of 3" bar for supported or refuted. Under plan.md that is undecided.

Under the issue's literal "mixed otherwise" the same numbers read as mixed (ch/sh is S, nothing else
is scored). Both readings are given; neither is supported or refuted.

What the one decidable pair shows: the positive control passed (A can see a B-sized ch/sh shift),
and A's ch/sh D is below B's equal-size 2.5th percentile and below A's own null 95th percentile.
That is the habit-of-the-B-scribes pattern for ch/sh alone. Hand 1 wrote 112 of A's 114 pages and
no B page, so "B scribes' habit" and "hand 1 differs from hands 2 and 3" cannot be told apart here
(T065 F060, T496 F585).

## Deciding values (IT2a)

Positive control, scored before A's D (stage `control`):

| Pair | twin pairs in A | plant (B equal-size median) | A null p99 | plant / p99 | planted above p99 (bar 18/20) | unplanted above p99 (check, <= 1) | status |
|---|---:|---:|---:|---:|---:|---:|---|
| ch/sh | 7 | +.0627 | +.0338 | 1.86 | 19/20 | 0/20 | passed |
| o/qo | 2 | +.0246 | +.0911 | n/a | not run | not run | undecided (< 5 twin pairs) |
| t/k | 1 | +.0576 | +.1372 | n/a | not run | not run | undecided (< 5 twin pairs) |

Manuscript (stage `score`):

| Pair | D in A | pairs d > 0 | B equal-size p2.5 (bar) | B median | B p97.5 | A null p95 (bar) | call |
|---|---:|---:|---:|---:|---:|---:|---|
| ch/sh | +.0139 | 5/7 | +.0401 | +.0627 | +.0831 | +.0254 | S: below both bars |
| o/qo | withheld | | +.0108 | +.0246 | +.0394 | +.0646 | undecided |
| t/k | withheld | | +.0399 | +.0576 | +.0743 | +.0974 | undecided |

Counts: A 1,391 lines and 7,733 mid-line tokens; B 2,382 lines and 17,664 mid-line tokens; B draws are
200 samples of 1,391 lines (no draw was excluded for any pair; see control_IT2a.json). B's full-size
pair counts are 9, 17 and 17, so B is rich in pairs where A is poor: A's token count, not the
transliteration, limits the test.

## ZL3b (exploratory, same code and bars)

| Pair | twin pairs in A | control | D in A | B p2.5 | B p97.5 | A null p95 | call |
|---|---:|---|---:|---:|---:|---:|---|
| ch/sh | 7 | 19/20, 0/20 | +.0172 | +.0399 | +.0849 | +.0262 | S |
| o/qo | 3 | not run | withheld | +.0101 | +.0417 | +.0566 | undecided |
| t/k | 0 | not run | withheld | +.0327 | +.0712 | n/a | undecided |

## Not deciding

By language and hand, own pair list at the 30-token threshold per cell, D with the twin-pair count in
brackets (full table in score_IT2a.md):

| Cell | lines | ch/sh | o/qo | t/k |
|---|---:|---|---|---|
| A, hand 1 | 1313 | +.0099 (7) | n/a (1) | n/a (0) |
| B, hand 2 | 1167 | +.0790 (5), null p99 +.0366 | +.0361 (8), p99 +.0317 | +.0360 (6), p99 +.0441 |
| B, hand 3 | 1079 | n/a (3) | +.0155 (9), p99 +.0347 | +.0787 (9), p99 +.0379 |
| B, all | 2382 | +.0637 (9) | +.0271 (17) | +.0559 (17) |

Exploratory, chosen after seeing that 2 of 3 pairs had too few twin pairs: the whole pipeline at a
15-token threshold (`results/t1612/explore_mintok15/`). A gets 11, 9 and 9 twin pairs. The controls
pass for ch/sh (20/20) and fail for o/qo (3/20; plant is 0.57 of A's null p99) and t/k (7/20; 0.98).
ch/sh gives D +.0247, which sits between A's null p95 (+.0228) and B's p2.5 (+.0452): mixed. The
verdict stays undecided. So at equal size A has the power to see B's ch/sh shift but not B's o/qo or
t/k shift; those two cannot be tested on A's 7,733 mid-line tokens.

Sensitivity with `*P` and `=P` lines added (exploratory): A ch/sh +.0138 (7 pairs), o/qo +.0095 (2),
t/k -.0024 (1); B +.0632, +.0270, +.0576. Same pair counts, same conclusion.

## Commands and exit codes

All run from the worktree root, `DL` = the data folder, Python standard library only, `nice -n 10`.

| Command | Exit |
|---|---:|
| `python3 -I -B scripts/t1612_drift.py DL results/t1612 control IT2a ZL3b` | 0 |
| `python3 -I -B scripts/t1612_drift.py DL results/t1612 score IT2a ZL3b` (PYTHONHASHSEED 0, 1, 2, 3, 4) | 0 each |
| `python3 -I -B scripts/t1612_drift.py DL results/t1612 control` and `score` again | 0, 0 |
| `python3 -I -B scripts/t1612_drift.py DL results/t1612 sensitivity` | 0 |
| `T1612_MINTOK=15 python3 -I -B scripts/t1612_drift.py DL results/t1612/explore_mintok15 control IT2a` then `score IT2a` | 0, 0 |

Determinism: the score stdout is byte-identical over hash seeds 0 to 4 (one md5); a second run of
`control`, `score` and `sensitivity` left every file in results/t1612 byte-identical (md5 compared).
Runtime: control about 24 s, score about 100 s.

## What the plan got wrong or left open

- The plan's pair definition produced too few twin pairs in A for o/qo and t/k. The bar (5 pairs) and
  threshold (30 tokens) are fixed by the rule and were not moved; the 15-token run is exploratory.
- "Undecided if fewer than 2 pairs are decidable" is my reading; the issue's "mixed otherwise" gives
  mixed. Both are stated above.
- B's equal-size draws are computed in stage `control` because the plant size is B's median. No A
  position value was computed before the control result was written.
- B has 7 pages of hand 5 and one of hand `@`; the by-hand rows show hands 2 and 3 only.
- Pair weight, locus set (`@P`, `+P`), the t/k rule (cth and ckh not t or k) and the plant mechanism
  were my choices where the issue is open; none was changed after a value.

## Files

`scripts/t1612_drift.py`; `results/t1612/`: plan.md, control_*.{md,json}, pairs_*.txt, score_*.{md,json},
sensitivity_*.md, sens_stdout.txt, explore_mintok15/.
