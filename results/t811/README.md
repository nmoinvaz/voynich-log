# T811 · Do the structure items hold in FG2a with the scorer frozen? (#414)

**Replicated**, by the fixed rule: 39 of 44 testable rows replicate in FG2a (89%, bar 80%), 5 are weaker and none
contradicts. Every row's ZL, GC2a, FG2a and CD2a values are in [t811.md](t811.md). Plan: [plan.md](plan.md).

| Reading | Testable | Replicates | Weaker | Contradicts | Not testable |
|---|---:|---:|---:|---:|---:|
| GC2a (T646) | 42 | 38 | 3 | 1 | 2 |
| FG2a | 44 | 39 | 5 | 0 | 0 |

34 rows replicate in both GC2a and FG2a. Only 1b (about one glyph adapts at each end) replicates in neither.

## The FG2a rows that are weaker

| Row | Claim | FG2a value | What misses the bar |
|---|---|---|---|
| 1a | dropping both ends beats dropping the first | 2.94 vs 2.38 / 2.13 vs 1.89 | B's gap is .24, bar .30 |
| 1b | about one glyph adapts at each end | a1b1 / a1b0 | B's best cut adapts no glyph at one end |
| 3b | common words bend as rare ones do | 1.95 (-5.19 to 11.65) / 1.22 (0.94 to 1.65) | A's interval is too wide |
| 6a | a word's first glyph echoes the word above | peak +.038, z 5.4, highest control +.071 | peak under .05, and German exceeds half of it |
| 9c | the `k`/`t` loop ties to nearby loops | z 4.73 | bar z 5 |

## Rows that replicate with less behind them

| Row | Note |
|---|---|
| 10c | FG2a has 98 label loci against ZL's 892, so the matched interval is wide (.882 to 1.000) |
| 11b | F is +.083 against ZL's +.218. It clears its bar, M +.045, which is lower too (ZL +.073) |

## Where FG2a does better than GC2a

1f, 7b and 9b replicate in FG2a and not in GC2a. 4a and 11a are testable in FG2a, since their controls pass on its
lines, and both replicate.

## CD2a, beside only

No call: CD2a lacks 66 language tags (F883). Three rows did not run, each because a control of its job failed: 11b
(T434b), L1 (T611, pooled control below 190) and L5 (T630).

## Checks

- Map check: passed, and was committed (f9f3ea28) before any item ran. The served FG2a reproduces T742's counts
  ([mapcheck.md](mapcheck.md)).
- The frozen scorer on T646's stored ZL and GC outputs returns `scores.json`, `scores.md` and `table.md` byte for byte.
- No item script or shared module has changed since T646's results were committed.
- All 38 FG2a jobs exit 0. On CD2a, T611 and T630 exit 1.
- Every scored FG2a row passes its job's control gate. Some controls that no row reads fail in FG2a: T419d's IT2a
  i-run cell in A, and T383a's Voynich plant, which fails in ZL and GC2a too.
- T630 prints "Required controls pass: False". That is control 1, which compares against ZL's logged values. T646's
  wrapper drops it for a served reading.

## Reruns

| Run | Job files compared | Byte-identical |
|---|---:|---:|
| FG2a | 112 | 110 |
| CD2a | 108 | 106 |

- The files that differ are `t419b.md` and `t419b.out`, in the column of T419b's planted control. It moves by .01 to .02
  with Python's hash seed, which T646 also records. Two FG2a runs of T419b with `PYTHONHASHSEED=0` are byte-identical.
  The job children run with `-I`, which ignores the variable.
- The FG2a scores are byte-identical. The CD2a scores differ only in the folder name inside L5's error message.
- The map check and `zl/repro.json` are byte-identical.

## Limits

- All readers saw the same pages. This rules out the reader as the source of an item, not chance in the pages.
- ZL values are T646's stored outputs. They were not rerun.
- FG2a marks no drawing gaps. As T646 did for GC2a, the wrapper flags the lines that have a gap in ZL or IT2a. The
  claims that need a gap's place are untestable.
- FG2a marks almost no uncertain spaces (4 against ZL's 2,460), so it gives one spacing only.

## How GC2a's row 7b is recorded

The frozen scorer and T646's README give 7b as contradicting GC2a, and T646's call as "in doubt". F790 counts no
contradiction by #255's rule and says the call is in doubt only under the plan's stricter reading. Under this issue's
rule, the scorer's reading would make GC2a "not replicated". FG2a has no contradiction, so its call does not depend on
this.

## Reading the raw files

The jobs and the scorer head the served reading "GC". In `fg/`, `cd/`, `score_fg/` and `score_cd/`, "GC" means FG2a or
CD2a. The scorer also writes a `table.md` with T646's GC2a header; it is not kept.

## Commands

```
scripts/t811_mapcheck.py   REPO BIBLES SCRIPTS DL results/t811
scripts/t811_run.sh FG results/t811/fg
scripts/t811_run.sh CD results/t811/cd
python3 -I -B scripts/t646_score.py results/t646/zl results/t811/fg results/t811/score_fg/scores.md results/t811/score_fg/scores.json
python3 -I -B scripts/t646_score.py results/t646/zl results/t811/cd results/t811/score_cd/scores.md results/t811/score_cd/scores.json
python3 -I -B scripts/t811_table.py
```

The T630 job reads ZL's logged counts from `zl/repro.json`, made by `t630_alternation.py ... results/t811/zl repro`.
The map check runs from the research archive, as the job runner does.
