# T1575 plan: independent recount of T811 (#1178)

Written before any count. Manuscript statistics only. No decoding.

## Inputs

- `dl/ivtff/FG2a-n.txt`, `ZL3b-n.txt`, `IT2a-n.txt` (CD2a-n.txt for the CD2a side checks).
- `results/t442/t442b_tables.json`, the table T742's plan and report state.
- The research archive (`voynich_20261028/data`) and `dl/bible`, as T646's jobs ask.
- T646's `scripts/t646_run.py`, `scripts/t646_score.py` and what they import, unedited.
- T646's stored `results/t646/zl/` and `results/t646/gc/`.

## Read before this plan

`results/t811/` (including `fg/runs.log`), the T811 and F912 rows, `results/t742/plan.md`, `t742.md` and the
first 3,000 bytes of `pre.json`, `results/t646/plan.md` and `README.md`, `scripts/t646_run.py`, `t646_score.py`,
`t442_ivtff.py`, `t442_load.py`, `t328_gap_junction.py`, part of `t330_margin_word.py` and `t658_screen.py`, the
import lists of the job scripts, and the docstring of `t646_check.py`. No `t811_*` script and not `t742_pairs.py`.

## Parse steps

**Served file** (`scripts/t1575_map.py`, standard library). Each locus line of the native file:

1. Keep the locus id and any `<...>` markup, and `.` and `,`.
2. In each remaining piece take `[a:b]` as `a` and drop `{}` braces, keeping their contents.
3. Split into units: `DZ`, `HZ`, `PZ`, `FZ`, then `@nnn;`, then one non-space character.
4. Replace each unit by its FG string. A unit not in the table, or mapped to `?`, becomes `?`.
5. Gap flags, T646's rule: a `P*` locus whose `page.line` has `<->` or `<~>` in ZL3b or IT2a gets a bare `<->`
   at the end. T358's copy puts it in place of the last `.`.

Other lines are kept as they stand.

**T742's count** (`scripts/t1575_map.py`, its own reader):

- Paragraph loci `P*`, pages with `$L=A` or `B`. Tokens split at `.`, `,`, `<->`, `<~>`. A paragraph starts at
  `<%>` or locator `@` and ends at `<$>`.
- A line's opener is its first token whose first unit is mapped. On the served file that is the first token
  that does not start with `?`. A line with none is dropped.
- Class: `ckh cth cph cfh` give `k t p f`; else `ch`, `sh`, or the first letter if in `y o d s q k t p f`; else
  `other`.
- Rows: consecutive `P*` loci of one page, the upper not ending a paragraph, the lower not starting one.
- Count rows whose class pair is y>o, y>d, o>q, d>q, s>q, q>ch or q>sh. Exact expectation: per page,
  uppers of class a times lowers of class b over rows.
- Map check: `P*` loci in both ZL3b and FG2a with the same token count, ZL's first token plain `a-z`. Classes
  fold `t k p f` into `other`. An unmapped FG first unit counts as a disagreement.
- Both on the native file (first unit mapped) and on the served file.

**Jobs.** `scripts/t1575_run.py` imports T646's runner, replaces only its `gc_file` with step 1 to 5 above, and
runs it as reading `GC`. 38 jobs: all of T646's except `t636` and `t643` (rows L2-L4, not scored on a served
reading). T630 reads `zl/repro.json`, made first by T630's `repro` stage on ZL through the same wrapper. The
runner's work argument is `scripts/`.

**Scores and table.** `scripts/t646_score.py` unedited on `results/t646/zl` and my FG2a folder, and once on
`results/t646/zl` and `results/t646/gc`. `scripts/t1575_table.py` builds the row table from those JSON files:
testable rows are `replicates`, `weaker`, `contradicts`; T811 is "replicated" if at least 80% of testable rows
replicate and none contradicts.

## Environment

My scripts use the standard library only. T646's jobs import numpy, so they run under `uv` with numpy, Python
3.14, `-I -B`, `nice -n 10`, one BLAS thread. None spawns workers. Two full runs go side by side (2 processes).
One job is timed first. The Mac mini is the runner; the issue names surface-laptop-4 and Python 3.10.

## Tolerances

- Exact: line, token, row, page, label and aligned-line counts, exact expectations, O/E, non-draw z, calls,
  tallies and gate outcomes. Each to the last printed digit.
- Draw-based (a shuffle z, a planted score, a negative-control count, a bootstrap bound): within 4 standard
  errors of the difference, `sqrt(SE_target^2 + SE_own^2)`, plus half the last printed digit, with the draw
  count the reviewed code ran. SE of a shuffle z over n draws: `sqrt((1 + z^2/2)/n)`. SE of a share or p:
  `sqrt(p(1-p)/n)`; at 0, 1 or the floor `1/(n+1)` in either run, from the pooled value,
  `sqrt(pbar(1-pbar)/n)` with `pbar = (hits_target + hits_own + 1)/(n_target + n_own + 2)`. SE of a 95%
  bootstrap bound over B draws: `2.671 * (width/3.92) / sqrt(B)`.
- A value that depends on set or dict order: report it over hash seeds 0 to 4 and judge by the spread. The job
  children run with `-I`, which ignores `PYTHONHASHSEED`, so those runs call the job without `-I` (`-B -s -P`).
- A control gate decided by one draw is judged by these rules too.

## Deciding checks

| Id | What | Tolerance |
|---|---|---|
| D1 | Served and native FG2a give T742's rows 3,190, pages 194, total 636, expectation 367.4, seven counts; map check 2,338 of 2,362 | exact |
| D2 | Each of the 44 FG2a values in `t811.md` | as above |
| D3 | Each of the 44 FG2a calls | exact |
| D4 | 39 of 44 testable replicate (89%, bar 80%); weaker are 1a, 1b, 3b, 6a, 9c; none contradicts; call "replicated" | exact |
| D5 | 34 rows replicate in both GC2a and FG2a; only 1b replicates in neither; GC2a 38 of 42, 3 weaker, 1 contradicting (7b) | exact |
| D6 | All 38 jobs exit 0; no scored row is `not testable` or `not run` | exact |
| D7 | The frozen scorer returns T646's `scores.json`, `scores.md`, `table.md` byte for byte from the stored ZL and GC folders | byte |
| D8 | 4a and 11a testable and replicating; 1f, 7b, 9b replicate in FG2a and not in GC2a; 11b F +.083 (ZL +.218), M +.045 (ZL +.073); 10c rests on 98 FG2a label loci against ZL's 892 | exact, F and M as D2 |

## Non-deciding checks

- F912's rerun claims (110 of 112 files identical, T419b's planted column following the hash seed): my two runs
  and my run against `results/t811/fg`.
- CD2a: pages with a language tag in ZL3b and none in CD2a (66), and T434b, T611 and T630 not running after
  their controls fail. No other CD2a job is rerun.
- `mapcheck.md`'s other values: openers, gap flags 639, unreadable 254 of 33,233, the served file's sha256.
- ZL, GC2a and CD2a columns of `t811.md` other than through D7.

## Decision

**Supported** if every deciding check passes. **Refuted** if one fails, with the concrete case. **Undecided** if
a deciding check cannot run. A value that reproduces only with the loader as it ran on 2026-12-22 is judged
under that loader and said so.

## Unstated by the report

Steps the report and task row leave open, taken as the reviewed code has them. Listed with their effects in
`unstated.csv` once T811's code is read, after the row table is pushed.

## Correction after the first map check

The first timed step split words at `<~>`, as the parse steps above say. FG2a's map check then gave 2,318 of 2,341
against T742's 2,338 of 2,362. The cause is that step: T742's plan states that `<~>` is a join, not a gap. T742's
reader now joins at `<~>`. The served file is unchanged, and `<~>` still counts for its gap flags, as in T646.

## Second correction to the map check

The join alone gives 2,314 of 2,337. The other cause is the `$L` filter, which I applied to the map check too.
T742's plan states it for the count rows only. The map check now takes every page.
