# T1604 plan: blind recount of T145

Frozen before any count. Issue #1207. Solver commit 73d38a1c (not used: stdlib only).

## Sources read before this plan

T145, T143, T127 rows of tasks.csv, F155, and results/t093_094_145_146_148.md, t127_129_092.md,
t142_143.md. Issue titles only for T1550; its closing comment and results/t1550/ stay closed.
No line of the T145, T143/T142 or T127 scripts, vx.py or their imports.

## Blind conventions (first pass)

Cantus, from dl/cantus/csv/chant.csv, field `volpiano`:

- A staff line is a piece of the string between runs of `7`.
- Its first note is the first of `8 9 a-h j-s A-H J-S`, lowercased. Clefs, barlines and accidentals
  (`i w x y z`) are not notes. A piece with no note is dropped.
- A chant is one CSV row with at least 2 staff lines.

Voynich, from dl/ivtff/ZL3b-n.txt:

- Pages with `$L` A or B. Lines are the P loci. A page needs at least 2 lines.
- `<...>` tags and comments removed, `[a:b]` reads `a`, braces removed and letters kept.
- The first glyph is the first a-z letter of the line.

Measure: adjacent pairs within a chant or page with the same first symbol, pooled, over all pairs.
Null: 200 shuffles of line order within each unit, `random.Random(1604)`.
Ratio = real / mean shuffled share. p = (1 + draws with share <= real) / 201.
Beside them: the exact mean, and the exact p from the shuffle distribution (not deciding).

Alternative chant selections, fixed now and reported as counts: at least 3 lines; distinct volpiano
strings; one row per cantus_id; first note case kept. Voynich alternative: ch, sh, cth, ckh, cph,
cfh as one glyph; all loci instead of P loci.

## Unstated steps after the blind pass

Once the blind counts are pushed, I read the reviewed code. Each convention it takes that the report
and rows leave unstated goes in the unstated-steps table, and the numbers are judged under it. A
stated rule that the code does not follow is judged as stated, with the code's reading beside it.
If the logged values need the loader of the logging date, both loaders are reported.

## Deciding rows and tolerances

Exact, matching the printed digits:

- D1-D3: units 2,853 (chant), 114 (A), 82 (B).
- D4-D6: real share 20.7%, 4.7%, 8.3%.

Draw-based, |own - target| <= 4*sqrt(SE_target^2 + SE_own^2) + half the last printed digit:

- D7-D9: shuffled share 20.3%, 12.2%, 14.5%. SE = sd of the per-draw share / sqrt(draws).
  SE_target uses my sd and the draw count the reviewed code ran.
- D10-D12: ratio 1.02, 0.39, 0.58. SE = ratio * SE_share / share.
- D13-D15: p 0.960, 0.005, 0.005. SE = sqrt(p(1-p)/draws). At 0, 1 or the floor 1/(draws+1) in
  either run, SE comes from pbar = (hits_target + hits_own + 1) / (n_target + n_own + 2).

Gates, judged by the same tolerance when one draw decides:

- G1: chant ratio >= 0.9, so "not Voynich-like" and the call is refuted.
- G2: A and B ratios <= 0.7 with p < 0.01, so "Voynich lines avoid".

A value that depends on set or dict order is reported over hash seeds 0-4 and judged by the spread.

Verdict: supported if D1-D15 match and G1, G2 and the call follow. Refuted if one fails, with a
concrete case. Undecided if a check cannot run. T127 and T143 values are context, not deciding.

## Runs

Python 3.10.0 standard library, one process at below-normal priority, PYTHONHASHSEED=0.
Two full runs must be byte-identical. Scripts are scripts/t1604_*; outputs are results/t1604/.
