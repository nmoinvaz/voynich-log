# T1263 · Independent recount of T679 (#866)

Written and pushed before any count. Rebuilds T679 from its README, plan, tables.md and F763, plus
the parent plans and READMEs they name (T658, T643, T644, T636, T637, T632, T442b). No script of
T679, T658 or any other reviewed task is imported or run. Python 3.10 standard library, one process
at below-normal priority. Reading reviewed code happens only after the blind counts are committed.

Solver standing rule: `git log -1 --format=%h -- solver` on origin/main is 73d38a1c. Not built;
the task is stdlib-only and writes only `scripts/t1263_*` and `results/t1263/`.

## What is recomputed

For ZL3b-n, IT2a-n and GC2a-n (files in `~/Source/voynich-log/dl/ivtff`):

1. Lines, paragraphs, roles and opening words.
2. The later-line edges (line i above line i+1, both past the first line of one paragraph) whose
   opening classes form one of the seven pairs y>o, y>d, o>q, d>q, s>q, q>ch, q>sh, with counts
   by Currier section and pooled.
3. Distinct word pairs, the ten largest word-pair counts, the raw top-ten share.
4. The positive-excess share (observed minus expected from the two donor pools).
5. The within-pool shuffle null: 10,000 draws, central 95% band, 99th percentile, upper tail.
6. The controls: 20 clean shuffles, 20 sixty-percent plants, 20 single-pair plants per reading.

## Reading conventions I take from the parents' prose (blind pass)

| Step | Convention |
|---|---|
| Pages | `<fNNN[rv][digit]>` pages only (no fRos); section from the page's `$L` (A or B); other pages dropped |
| Lines | loci whose type starts with `P`; text = remainder after the locus `>` |
| Comments | `<!...>` removed first |
| Paragraph start | `<%>` in the line, or the first P line on a page; `<$>` ends nothing by itself |
| Words | split on `.` `,` and `<->` `<~>`; `[a:b]` takes `a`; `{x}` keeps x; `@NNN;` is one unit |
| Readable word | non-empty and no `?` after rendering |
| Opening word | first readable word of the line; a line with none is lost |
| Opening class | `ckh`,`cth`,`cph`,`cfh` -> k,t,p,f; then `ch`,`sh`; else first letter if in q,o,d,y,s,t,k,p,f; else other |
| GC2a | each character (or `@NNN;`) mapped by the stored pooled GC table in `results/t442/t442b_tables.json`; a word with an unmapped unit is unreadable |
| Roles | by position among a paragraph's retained lines, priority only, first, last, second, middle |
| Edges | pairs (i, i+1) with i >= 2 within a paragraph; both lines past the first |

If a published pin (below) fails under these, I change one convention at a time, record it as
fitted in the README, and keep the blind pass in the output.

## Pins checked before the null (exact)

ZL3b: later edges 624 with the A/B/pooled class-pair table of tables.md (92, 110, 124, 119, 73,
56, 50). IT2a 626 and GC2a 601 with their tables. T643 mobility: ZL 234 and 478 paragraphs, 1557
and 2466 lines (A, B); IT2a 253 and 493 paragraphs, same line counts. T442b: GC unreadable tokens
685 of 36,663.

## Null and statistics

- Pool key: (section, role, opening class), over every retained line, whether or not it sits in an
  edge. Each pool holds its lines' whole opening words, sorted, then permuted as one list.
- Draw d of a reading uses `random.Random(679)` restarted per reading; each pool's index permutation is
  `rng.shuffle(list(range(n)))` taken in sorted pool-key order. All texts of a reading (observed,
  clean, plant, single) use the same index permutations on the same slots. 10,000 draws.
- Each line gets one word per draw and uses it in both its edges.
- Raw share = sum of the ten largest ordered word-pair counts / edges. Ranks tie by EVA spelling
  (above, then below); the sum does not depend on ties.
- Excess: expected(w1,w2) = sum over pool pairs (P above, Q below) of
  edges(P,Q) * c_P(w1)/n_P * c_Q(w2)/n_Q. Positive differences obs - exp, top ten / all positive
  mass; undefined at zero mass. Observed share also computed with exact fractions.
- Percentiles: linear interpolation at position (N-1)p on the sorted draws, N = 10,000.
- Upper tail = (1 + number of draws with share >= observed) / (N + 1). Raw shares compared as
  integers (top-ten count), so ties are exact. Excess shares compared as floats with a 1e-9
  tolerance, and the number of draws within it is reported.
- Verdict: formula if share > P99 strictly and >= 0.5; spread if inside the inclusive central 95%
  [P2.5, P97.5] or <= 0.3; else mixed.

## Controls (before observed scoring)

- Clean: 20 shuffles per reading from `Random(1679)` (a within-pool permutation of the observed
  words, drawn in sorted pool-key order), each scored against the 10,000 draws. At most one of
  20 may be called formula.
- Sixty-percent plant: on each clean base choose round-half-up(0.6 * edges) edges without
  replacement; replace both endpoint words with one reserved invented type per class
  (`%o`, `%q`, ...). Affected edges = all edges whose two endpoints now hold invented words.
  Score against permutations of the changed inventories. At least 18 of 20 must call formula.
- Single plant (`Random(2679)`, same bases): round-half-up(0.2 * edges) edges inside the most
  frequent eligible directed class pair (ties in the order y>o, y>d, o>q, d>q, s>q, q>ch, q>sh),
  both endpoints replaced by one invented pair. Capacity = edges in that class pair; infeasible if
  below the target. Reported, not gating.
- Checks on invented paragraphs: role assignment, overlapping edges, the fast top-ten against a
  direct dictionary count, and expected counts against exhaustive permutations of small pools.
  `--mutate=expected`, `--mutate=rank` and `--mutate=plant` keep deliberate errors runnable.

## Tolerances (fixed now)

Exact (must equal the published figure at its printed precision): edge counts by section and
class pair, distinct word-pair counts, top-ten counts, shares (6 decimals), positive types, top-ten
and total excess (4 decimals), the ten ranked pairs with observed counts and expectations
(5 decimals), clean/plant/single feasibility and capacities.

Draw-based, N = 10,000 my own draws:

| Value | Matches if |
|---|---|
| Upper tail p | published p within 3 sqrt(p(1-p)/N) of mine, p = my value |
| P2.5, P97.5, P99 of a share | published value lies between my order statistics at ranks Np -/+ 3 sqrt(Np(1-p)) |
| Clean formula calls | at most 1 of 20 |
| Plant formula calls | at least 18 of 20 |
| Single plant calls | same feasibility as published; 0 formula calls |
| Verdict labels (spread/mixed) | equal to published |

## Decision

supported: every exact value equal, every draw value inside its tolerance, controls pass.
refuted: any check fails under the adopted conventions, with the file:line case in checks.csv.
undecided: a check cannot run. Unstated steps are listed in the README with their measured effect.
