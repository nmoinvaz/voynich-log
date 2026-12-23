# T1141: independent recount of T406 (issue #744)

**Verdict: supported.** Under T406's own parse conventions every pair count, every joined count, every
N-symbol string and every ratio to chance reproduces, in ZL3b and IT2a, for A+B, A and B. Four parse steps
the plan leaves unstated had to be taken from T406's code; my blind pass without them failed 23 of 46
decisive checks (all on counts).

Solver commit (`git log -1 --format=%h -- solver`, origin/main 1483b259): 73d38a1c, not built; the task
reads no solver output. Python 3.10.0, standard library, one process at below-normal priority.

## Result

Mine = `run/counts.csv` (T406 conventions, 500 draws, seed string `t1141:<text>:<lang>`). The null and z in
brackets are exact (permutation mean and variance by the Hoeffding formula), which has no draw error.
Ratio = joined / null, mine from the sampled null.

| Row | Pairs | Joined k | Published joined | Null mine (exact) | Published null | Excess mine | Published excess | z mine (exact) | Published z | Ratio mine | Ratio published |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ZL A+B N | 1816 | 385 | 0.2120 | 0.1571 (0.1574) | 0.1569 | +0.0549 | +0.0551 | 9.8 (9.5) | 10.2 | 1.349 | 1.351 |
| ZL A+B C | 27619 | 1422 | 0.0515 | 0.0241 (0.0241) | 0.0241 | +0.0274 | +0.0274 | 35.2 (34.5) | 35.8 | 2.134 | 2.137 |
| ZL A N | 826 | 166 | 0.2010 | 0.1578 (0.1579) | 0.1586 | +0.0432 | +0.0424 | 5.1 (5.1) | 5.1 | 1.274 | 1.267 |
| ZL A C | 8293 | 292 | 0.0352 | 0.0177 (0.0177) | 0.0178 | +0.0175 | +0.0174 | 14.9 (13.6) | 13.7 | 1.984 | 1.978 |
| ZL B N | 990 | 174 | 0.1758 | 0.1206 (0.1206) | 0.1203 | +0.0551 | +0.0555 | 7.4 (7.4) | 7.4 | 1.457 | 1.461 |
| ZL B C | 19326 | 922 | 0.0477 | 0.0201 (0.0202) | 0.0202 | +0.0276 | +0.0275 | 29.4 (31.4) | 30.7 | 2.370 | 2.361 |
| IT2a A+B N | 1604 | 181 | 0.1128 | 0.0903 (0.0907) | 0.0907 | +0.0225 | +0.0222 | 4.7 (4.5) | 4.4 | 1.249 | 1.244 |
| IT2a A+B C | 27482 | 1082 | 0.0394 | 0.0186 (0.0185) | 0.0185 | +0.0208 | +0.0209 | 29.9 (29.7) | 28.9 | 2.122 | 2.130 |
| IT2a A N | 748 | 79 | 0.1056 | 0.1041 (0.1038) | 0.1041 | +0.0015 | +0.0015 | 0.2 (0.2) | 0.2 | 1.015 | 1.014 |
| IT2a A C | 8220 | 183 | 0.0223 | 0.0118 (0.0119) | 0.0119 | +0.0105 | +0.0104 | 10.0 (9.7) | 10.4 | 1.887 | 1.874 |
| IT2a B N | 856 | 72 | 0.0841 | 0.0544 (0.0545) | 0.0543 | +0.0297 | +0.0298 | 4.7 (4.9) | 5.1 | 1.546 | 1.549 |
| IT2a B C | 19262 | 711 | 0.0369 | 0.0157 (0.0157) | 0.0157 | +0.0212 | +0.0212 | 28.4 (27.0) | 26.7 | 2.354 | 2.350 |

The four headline ratios (A+B), against the issue's two-decimal values:

| Row | Issue | Mine, sampled null | Mine, exact null | Tolerance (3 se + 0.005) | Verdict |
|---|---:|---:|---:|---:|---|
| ZL closer-final (C) | 2.14 | 2.134 | 2.134 | 0.014 | match |
| IT2a closer-final (C) | 2.13 | 2.122 | 2.129 | 0.016 | match |
| ZL non-closing (N) | 1.35 | 1.349 | 1.347 | 0.012 | match |
| IT2a non-closing (N) | 1.24 | 1.249 | 1.244 | 0.014 | match |

The issue's 2.14 for ZL C comes from the rounded table digits (.0515 / .0241 = 2.137); from the exact joined
rate it is 2.13.

## Acceptance

| Criterion | Result |
|---|---|
| plan.md committed before any check | yes, 601863bd (tolerances written there) |
| T406 scripts not imported or run before my counts were committed | yes; blind counts committed at ece6f7e7, `scripts/t406_fragments.py` read afterwards |
| Pairs, joined counts, N-symbol strings | 12/12 pairs exact, 12/12 joined equal at the printed 4 decimals, 6/6 N-symbol strings equal |
| Every ratio matches | 12/12 ratios, 4/4 issue ratios |
| Null, excess, z (secondary) | 72/72 inside tolerance, 0 failures |
| checks.csv with every failing case as file:line | `checks.csv`: reviewed run 0 FAIL of 118 rows; the blind pass (negative control) has 35 FAIL rows, each with its published.csv and t406.md line |
| Two runs byte-identical | `counts.csv`, `checks.csv`, `conventions.txt` identical (cmp) |

Tolerances are in plan.md. Joined is compared as a count k with `format(k/pairs, ".4f")` equal to the printed
rate; for the four rows with more than 10,000 pairs the printed rate does not pin k alone, so k is consistent
with the print, not proven equal to T406's k.

## Unstated steps

`unstated.csv` holds the full table with the rows changed by each convention. Summary of what T406's code does
that its plan does not say. "Alone" = flip that one step from my blind pass; "dropped" = remove it from the
T406 set.

| Step | My blind choice | T406 code | Effect |
|---|---|---|---|
| Unreadable word (`?`, apostrophe, `@NNN;`, any non `[a-z]` word) | breaks adjacency | dropped, its neighbours become a pair | decides the IT2a pair counts and part of ZL's: dropping it from the T406 set moves ZL A+B N 1816 to 1797 |
| Apostrophe | removed, word kept | whole word dropped | ZL only; dropped from the T406 set, ZL A+B N 1816 to 1835 |
| Page set | every `$L=A/B` header (ZL `fRos` included) | `f<digits>[rv]<digit>?` | removes ZL `fRos`, 3 N and 23 C pairs in B; no effect on IT2a |
| P locus pattern | any flag or suffix | flag `[@+*=~&]?`, `P\w?` | same effect as the page set here |
| Join of two words | string concatenation | glyph-tuple concatenation, so `c`+`hol` is not `chol` | IT2a A+B N joined 182 under strings, 181 under T406 (printed .1128 needs 181) |
| Sd of the draws | n-1 | n | none on any count; z only |
| 20% rule denominator | words holding the symbol | occurrences of the symbol in 2+ symbol words | none; N-symbol strings identical |
| Trailing `-` `=`, `[a]` without colon | stripped / left | dropped / read as `a` | none |
| `{x}` | letters kept | letters kept | same; dropping the group would change ZL counts and the N set |
| `<->` | ends adjacency | ends adjacency | same; ignoring it (from my blind set) adds about 730 pairs in ZL and 760 in IT2a |
| Type use | counted over the row's own words | same | same |
| Null group, draws, class rule | (page, class); 500; last symbol | same | same |

Taken from the reviewed code after my blind pass failed the counts (fitted, not independent confirmation):
unreadable-word bridging, apostrophe drop, page set, glyph-tuple join, population sd. Kept from the plan and
confirmed without fitting: the class rule (all six N-symbol strings equal in the blind pass), the join test,
type use over the row, within page and class permutation.

## Disagreements with the text

1. T406's plan says adjacent pairs; its code pairs words across a dropped unreadable word. The numbers follow
   the code.
2. T406's plan says "the two words written together make a type"; its code compares glyph tuples. Under a
   string join one printed rate (IT2a A+B N) would be .1135, not .1128. No verdict effect.
3. F430's "twice chance whatever the first ends in" holds for closer-final words (2.13 and 2.13 times) but not
   non-closing ones (1.35, 1.24), as F1209 already notes. The recount agrees with F1209.
4. The Latin control rows are not recounted. The plan does not say which Latin text, how it is poured into the
   lines or how words are cut. They are outside this verdict.

## How independent

- The reader, tokeniser, class rule, join test and nulls are my own code in `scripts/t1141_recount.py`.
- Written from t406.md, the plan row in tasks.csv and F430 only. T406's script and its helpers (`t328`
  `lines`, `vx.glyphs`, `song_check.TOK`) were read only after the blind counts were pushed.
- The glyph pattern `cth|ckh|cph|cfh|ch|sh|[a-z]` came from the printed N-symbol strings, which parse as one
  sorted list of those glyphs.
- Draws use my own seed, so the null is a fresh sample, not a replay of T406's draw stream.
- The negative control is the blind run: the same compare script fails 23 of 46 decisive checks and 12 of 72
  secondary checks on it (`blind/checks.csv`), all through pair or joined counts.

## Files and commands

```
results/t1141/
  plan.md  published.csv  checks.csv  unstated.csv  README.md
  blind/{counts.csv,checks.csv,conventions.txt}   blind pass, T406 conventions off
  blind_run.log
  run/{counts.csv,checks.csv,conventions.txt}     T406 conventions on
```

| Command | Exit | Time |
|---|---:|---|
| `python3 -I -B scripts/t1141_recount.py DL results/t1141/blind` | 0 | a few minutes (not timed) |
| `bash scripts/t1141_run.sh results/t1141/run` (recount with the T406 set, then compare) | 0 | 2 min 15 s |
| same, second run into a scratch folder; `cmp` on the three files | 0, identical | 2 min 15 s |
| `python3 -I -B scripts/t1141_toggles.py DL results/t1141/unstated.csv` | 0 | about 3 min |
| `python3 -I -B scripts/t1141_compare.py results/t1141/published.csv results/t1141/blind/counts.csv results/t1141/blind/checks.csv blind` | 0 | seconds |

`checks.csv` is `run/checks.csv` followed by `blind/checks.csv` without its header.

DL is `C:/Users/nathan/Source/voynich-log/dl`. Data: `ivtff/ZL3b-n.txt`, `ivtff/IT2a-n.txt`.

## Recommended tasks

None.
