# T1726 plan: independent recount of T1584 (Spearman tied-rank check)

Written before any count. Python standard library only. Own scripts only: scripts/t1726_*.py.

## Read before counting

results/t1584/README.md and plan.md, results/t1572/README.md and plan.md, the T1584 and T1572 rows
of tasks.csv. Also printed by the same row search, before any count: the F1661, F1651, F062 and F094
rows of findings.csv and the T063 and T097 rows of tasks.csv. The F062 row gives the language values
(Latin +.09, Italian -.02, German -.04, Finnish -.02, Vietnamese -.18) and says Timm is cut into
8-word lines. This is a departure from "T1584 and T1572 rows only". Nothing below was tuned to them.
Not opened before blind.csv: any t1584*/t1572* script, any producer script, vx.py, mx.py, any
results/tNNN.md of a producer, results/t1584/raw, run.log, rows.csv, checks.csv.

## Scope that the reports allow a blind rebuild of

The reports define only the stream rho (T066, T097): Spearman of across-break against within-word
obs/exp (steps in results/t1572/plan.md, 4 to 7). That covers F062 and F094 (Voynich A, B, Timm, five
languages). The other producers (T063, T075, T076, T077, T086/T087, T091, T101/T104) are not defined
in any report I may read, and the chant text (dl/cantus) is not on this sprite.

- Stage A (blind): stream rho, first-seen and average ranks, both loaders. Saved to blind.csv before
  any script is read.
- Stage B (after blind.csv): read the producers, run each unedited under my own wrapper
  scripts/t1726_run.py that replaces t063_two_processes.rank, under both loaders, both ranks, hash
  seeds 0 to 4. Compare with results/tNNN.md (logged) and with the numbers in T1584's README.
  Every Stage B convention comes from the reviewed code and goes in unstated.csv.
- Chant rows (F094 chant +.94/+.89/+.86, chant sample 1,659): cannot run without dl/cantus.
  F094's call cannot be judged. Stated as undecided for F094, not as a fail.

## Blind parse conventions (taken from the T1572 plan, with my choices where it is silent)

1. Voynich: dl/ivtff/ZL3b-n.txt, loci with type P (`<f1r.1,@P0>`), language $L from the page header.
   Inline `<...>` removed, `[a:b]` takes a, words split on `.` and `,`, words with `?` dropped,
   pairs stay inside a line. Glyphs are single characters. `@NNN;` codes are removed with the tags.
   Logged loader: `{...}` removed with its content. Committed loader: braces removed, letters kept.
2. Timm: timm_generated_text.txt, `#` lines dropped. Primary: one line per line (T1572 plan). Alt:
   8-word lines (F062 row). Both computed.
3. Languages: Latin, Italian, German, Finnish, Vietnamese .xml, `<seg>` verse text, lower case, runs
   of letters, first 30,000 words, lines of 8 words, glyphs = characters.
4. Cells: across pair = (last glyph of a unit, first glyph of the next unit in the line); within
   pair = adjacent glyphs in one unit. Expected = row total x column total / table total.
   Primary: cells with across expected >= 20 and across count > 0 and within expected > 0
   (T1572 README says the code does this). Alt: expected >= 20 in both tables (T1572 plan text).
5. rho: Pearson on ranks. First-seen: tied values get distinct ranks in first-seen order of the
   list (cell order = sorted by cell key). Average: tied values share the mean rank. Equal means
   exactly equal floats. First-seen depends on cell order, which I fix as sorted keys; this may
   differ from the reviewed code's order. Differences are listed, not hidden.

## Tolerances (all deterministic, no draws in Stage A)

| Value | Rule |
|---|---|
| unit counts (A 11,232, B 23,039 logged; 11,194, 22,996 committed) | exact |
| rho | equal after rounding to 2 decimals |
| call F062 (A and B each exceed all 5 languages by >= .2) | follows from the rho values |
| Vietnamese -.18 to -.06, Timm +.12 to +.16, A +.46 to +.47, Italian -.02 to +.01 | each rho equal at 2 decimals |

First-seen ties depend on cell order, so a first-seen rho that misses by <= .02 is reported as
"order-dependent" and judged on the average-rank value and the call, not as refuting.

Stage B tolerances:
- Producer output under the original rank and the logged loader vs results/tNNN.md: byte equal on
  the numbers printed there (counts, rho, O/E, z exact to the last printed digit).
- Permutation p (T063 A .135 and B .060, T091 .854; 2,000 draws in each run): within
  4*sqrt(SE_t^2 + SE_o^2) + half the last printed digit, SE = sqrt(p(1-p)/2000); at p of 0, 1 or
  1/2001 use pbar = (h_t + h_o + 1)/(n_t + n_o + 2). If both runs use the same seed the p must be
  identical. Tolerances: .135 -> .0437, .060 -> .0306, .854 -> .0451.
- Hash seeds 0 to 4: all five outputs reported; judged by spread (zero expected).
- Average-rank changes quoted in T1584 README (e.g. T103 Latin syllables +.14 to +.25, T091 partial
  rho +.13 to +.14, T075 control -.04 to +.05, T076 control -.61 to -.03): rho at 2 decimals equal.
- Call vs its bar (bars from T1584 plan table): no call may cross.

## Deciding rows

Stage A: Voynich A and B units and rho (logged loader), Timm and five-language rho (first-seen and
average), F062 call. Stage B: for each of the nine producers, the original-rank reproduction and the
call under both rankings; the moved values listed above. Committed-loader values decide nothing.

## Controls and abstain conditions

- Positive control for the swap: a vector with ties gives different rho under the two ranks; a vector
  without ties gives equal rho; known rho of a hand-made case (x=[1,2,3,4], y=[1,1,2,2]: average
  rank rho = 0.8944; checked by hand). Reported before the manuscript rows.
- Negative control: my stream rho on a word-shuffled Latin text (units permuted within the
  text, seed 1) should sit near 0.
- Abstain (undecided): the original-rank reproduction of a producer does not match its logged file
  and I cannot find a reason from the code; chant data missing for F094's chant rows; a producer
  cannot run.
- Verdict: supported if every deciding value matches and calls follow; refuted if one fails, with the
  case; undecided if a check cannot run. Missing chant data makes the F094 chant gate undecided and
  is listed separately; it does not by itself fail the other findings.

## Amendments after the plan was written (all before blind.csv was saved unless stated)

- The first blind run read the four non-Latin Bibles as zero units (their `<seg>` tags use double
  quotes). I fixed the parser and reran. No value had been compared with a target.
- The negative control (word-shuffled Latin) was expected near 0. It gave +.12, near the language
  values, so it does not separate stream from non-stream text. Reported as is.
- Chant data: dl/cantus is absent, so the blind pass could not run it. After the code was read, the
  producers turned out to take chant from a committed cache (results/mx_chants.json). Chant rows are
  therefore judged through the producers in Stage B, not recounted from the raw Cantus export.
- After blind.csv was saved and the producers were read: scripts/t1726_conv.py repeats the blind
  recount with the reviewed code's conventions (unstated.csv), judged by the same tolerances (conv.csv).
- Stage B check design added after the first run: the committed-loader T063 output has one tied cell
  (B p .157 vs .163), so for it rho must be equal and p within the draw tolerance, not identical.
- plan.md was written in the working tree. Nothing is committed or pushed from this sprite.
