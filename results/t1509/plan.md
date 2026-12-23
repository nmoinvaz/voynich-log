# T1509 · Recount of T1294, conjugate leaves outside the herbal quires (#1112)

Pushed before any count.

## Exposure

Read before counting: results/t1294/, results/t1286/ (README, plan, control CSVs),
the T1294, T1286 and T1509 task rows, F1374, F1376, F303 and issue #1112.
No t1294 or t1286 script or log has been opened. The T1286 plan names
`scripts/t442_ivtff.py` as the shared reader. It counts as a T1294 import and
stays unopened until the counts are pushed. The recount uses its own parser.
It was written against the IVTFF markup seen in the two data files.

The recounter has read other loaders in this repository (zl_lines, vx.py,
mx.py, fold.py).

## Run setup

Mac mini, not the runner named in the issue. Python 3.14 `-I -B`, standard
library only, one process at `nice -n 10`. Data: `~/Source/voynich-log/dl/ivtff`.

| File | SHA-256 |
|---|---|
| ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| IT2a-n.txt | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |

## Parse

1. Page headers come from ZL3b for both readings: `<fNr> <! $Q=.. $F=.. ...>`.
   The named Rosettes page `fRos` is omitted.
2. Each reading supplies its own locus lines. A locus belongs to the page in its
   identifier. Only loci whose type letter is P are used.
3. `<->` and `<~>` split words. Every other `<...>` tag is removed without
   splitting: comments, `<%>`, `<$>` and inline hand tags.
4. `[a:b]` keeps the first choice. Braces are removed and their letters kept.
5. Split on dots, commas, gaps and white space. Keep a word only if all of it
   matches `[a-z]+`.

## Selection

1. A quire is excluded if any ZL3b page in it has `$I=H`.
2. A leaf is (`$Q`, `$F`), its sheet (`$Q`, `$B`). All panels must agree on the
   folio number and on `$B`. Surviving leaves are ranked from 1 within a quire
   in `$F` letter order, before any other filter. Folio numbers must rise with rank.
3. A leaf is eligible if every panel has an `$I` code other than H, one `$H`
   digit and one `$L` letter (A or B) across panels, both an r and a v panel,
   and at least one kept word on each side in the reading under test.
4. Pairs are formed within (quire, hand, language). The same `$B` makes a
   conjugate pair. Its pool is every pair with different `$B` at the same rank
   distance in the same stratum. An empty pool leaves it unmatched.

## Statistic, null and control

- Vector: word counts of the leaf's P loci, recto then verso. Similarity: cosine.
- D: mean over matched conjugates of cosine minus the mean of its pool.
- Null: 20,000 draws, one uniform pool member per target. Pool means stay fixed.
  Upper p = (1 + draws at or above D) / 20,001. Lower p likewise. `math.fsum`,
  no rounding.
- Control: 20 trials per reading from the original words. In every eligible
  conjugate pair, matched or not, a fair coin picks the recipient. 5% of its
  positions, rounded half up, are drawn without replacement. Each gets a uniform
  draw with replacement from the original partner. Vectors and pools are rebuilt
  and membership stays fixed. A trial counts if upper p < .01.
- Python `random.Random`. Seeds as the T1286 plan states them: base 1286000
  (ZL3b) and 1287000 (IT2a), plus trial for planting, plus 100 plus trial for
  its null, plus 100 for the observed null. Pairs are sorted by folio and
  strata by (quire, distance, hand, language). How the target consumed the
  generator is not stated, so draw-based values may differ.
- Nothing depends on set or dict order. Hash seeds are not swept unless the
  reviewed code turns out to.

## Tolerances

Exact values:

| Value | Match |
|---|---|
| leaf, pair and matched counts, matched folios | equal |
| D in F1376 (+.071, +.077) | equal when rounded to 3 decimals |
| D and maximum pseudo-D in the README | equal when rounded to 10 decimals |
| positive contrasts, verdict | equal |

Draw-based values: |target − own| ≤ 4·sqrt(SE_target² + SE_own²) + half the last
printed digit. SE = sqrt(p(1−p)/n). For a p value, p = (1 + hits)/20,001,
n = 20,000 and the half digit is half of 1/20,001. For a control count, p is
the share of trials detected, n = 20, and the tolerance is in trials with half
a trial added. If either run sits at 0, at all hits or at the floor 1/20,001,
both SEs use pbar = (hits_target + hits_own + 1)/(n_target + n_own + 2).
n is replaced by the draw count the target's code ran once that code is read.

## Which rows decide

Deciding, all from F1376 and the issue hypothesis:

1. Matched pairs, 9 in each reading.
2. Matched pairs by stratum: M hand 2 B 4, S hand 1 A 1, T hand 3 B 4.
3. D in each reading.
4. Upper p in each reading.
5. Control count in each reading, and 16 of 20 or more.
6. The call: D > 0 and upper p < .01 in both readings.

All other README, CSV and pair-table values are compared and reported in
checks.csv as not deciding. A mismatch there is listed, with its cause if found.

Verdict: supported if every deciding row passes. Refuted if one fails, with the
concrete case. Undecided if a check cannot run.

## Order of work

1. `gate`: leaves, pairs and control. Commit.
2. `score`: D and the null. Run everything twice and `cmp`. Commit and push.
3. Then read T1294's code and list the steps this plan or T1294's left open.
