# T908: does an independent recount reproduce T896's word after mid-line m?

**Supported.** Counted from `results/t896/plan.md` and `README.md` alone, then with the unstated
steps read from `scripts/t896_restart.py`, all 30 rows of `results/t896/result.csv` match: pair
counts and strata exactly, d and SE to four decimals (largest difference 0.0000). The six decisive
rows and the refuted rule (smallest d + 1.96 SE below .25: ZL 0.085, IT2a 0.068) follow.

The plan alone does not fix the answer. Two unstated steps change a decisive number at two
decimals (glyph units, and how pages without `$L` group). Both are plan defects, not failing checks.

## Rule

Supported if every decisive number reproduces with unstated steps read from the reviewed code.
Decisive: `pairs_m`, `pairs_x`, `strata`, `d`, `SE` for ZL3b and IT2a against r, l, n.

## Order and deviations

1. `plan.md` written first.
2. First recount (`recount_pass1.csv`, char units, each `$L`-less page its own group) ran before the
   controls. That was out of order. It was a probe, not the scored run.
3. Controls (`controls.csv`) then passed. The first control run (`controls_first_run.csv`) failed C4:
   its expectation was wrong, since shifting the m arm also changes the pooled variance and so the
   SE. The check was cut to the shift in d, which is exact. No Voynich number was changed by this.
4. The reviewed code was read after the first recount. Its conventions gave `recount_final.csv`.

## Results (`checks.csv`, rows by convention)

| convention | rows passing (of 30) | decisive passing (of 6) | max abs diff d | max abs diff SE |
|---|---|---|---|---|
| reviewed code's | 30 | 6 | 0.0000 | 0.0000 |
| each `$L`-less page its own group | 25 | 3 | 0.0097 | 0.0009 |
| pass 1: single letters, apostrophe attached, each `$L`-less page its own group | 4 | 1 | 0.1898 | 0.2168 |

Primary rows under the reviewed code's conventions (mine equals T896 at four decimals):

| reading | closer | m pairs | x pairs | strata | d | SE |
|---|---|---|---|---|---|---|
| ZL3b | r | 207 | 1595 | 94 | +0.4724 | 0.0951 |
| ZL3b | l | 205 | 1473 | 91 | -0.0837 | 0.0859 |
| ZL3b | n | 212 | 1630 | 97 | +0.0119 | 0.0915 |
| IT2a | r | 221 | 1600 | 102 | +0.4278 | 0.0931 |
| IT2a | l | 217 | 1538 | 98 | -0.0974 | 0.0845 |
| IT2a | n | 222 | 1675 | 104 | -0.0130 | 0.0895 |

Also reproduced: language A and B rows, comma rows (3/4/2 m pairs in ZL3b, none in IT2a), the
drawing-gap rows, the gate's m-pair counts (213 / 224).

p values are Monte Carlo in both. Mine use 20,000 draws, T896's 100,000, so floors differ (5e-5 vs
1e-5). All 24 p_high values agree within 3 binomial SE (`p_checks.csv`). p is not decisive here, and
the verdict does not depend on a draw. Neither d nor SE uses draws.

## Unstated steps

Each is judged under the reviewed code's convention. Effect is the change in the six primary rows
if the other reading is taken (`variants/`).

| step | plan says | code does (`scripts/t896_restart.py`) | other reading | effect at 2 dp |
|---|---|---|---|---|
| glyph units | "a rare glyph code is one unit" | `cth ckh cph cfh ch sh` and `@N;` are units, else one char (:14) | single EVA letters | all 6 rows differ in d or SE; ZL n d +.01 becomes -.06 |
| pages with no `$L` | "form their own group" | one shared group `-` (:45-46) | one group per page | ZL l -.08 becomes -.09, IT2a l -.10 becomes -.11, ZL r SE .10 becomes .09 (.0951 vs .0942); 3 of 6 decisive rows differ |
| apostrophe | not mentioned | its own unit (:14, via `.`) | attached to the letter before | ZL l d -.08 becomes -.09 and ZL r SE .10 becomes .09 (.0951 vs .0948); others same |
| `c'y`-type braces and `[a:b]` | `[a:b]` takes a; braces removed | bracket rule on :28, braces on :30, so `[{cto}:@194;]` gives `cto` | none tried | none |
| comments and tags | not mentioned | `<!...>` and every other `<...>` deleted (:26-27) | same | none |
| word split | `.`, `,`, `<->`, `<~>` | also any whitespace (:30) | same | none |
| mixed separators (`.,`) | not mentioned | drawing > comma only if no `.` > space (:32) | strongest gap wins | none; 3 lines in ZL |
| page | not mentioned | page from the locus name; language from the page header (:43-51) | header page | none |
| locus type | "type P" | second character after the comma is `P`; Pb, Pc, Pr, Pt, P0 all count (:49) | P0 only | not tried |
| words after a mid-line m | left out of mid counts | left out whatever the gap before them (:60) | only after a space | not tried |
| first and last words | "including a line's first word" | any word with a successor, last pair included | same | none |
| input file | ZL3b, IT2a | `voynich_20261028/data/*-n.txt`, utf-8 with replace (:41) | `dl/ivtff` copy | identical sha256; no non-ASCII bytes |

The last three rows marked "not tried" were read and are consistent with the plan's wording. I did
not measure alternatives for them.

## Failing cases

None under the reviewed code's conventions. The plan defects are at `results/t896/plan.md`
"Score" (units, `$L`-less pages) and "Text" (apostrophes), with the code lines in the table.

## Limits

- Not checked: the gate (stand-in trials, 1,000 draws each), `shares.csv`, the post-hoc matching
  numbers in the T896 README, `verdict.csv` beyond the d + 1.96 SE rule.
- A match shows the code does what the plan and my reading say. It does not show the units or
  grouping are the right ones. T896's own note that d_l and d_n stay within -.10 to +.10 is not
  rechecked.
- The recount shares the reviewed code's reading of the unstated steps, so a flaw in one of them
  would not show.

## Files

`plan.md`, `checks.csv`, `extra_checks.csv`, `p_checks.csv`, `controls.csv`, `controls_first_run.csv`,
`recount_final.csv`, `recount_pass1.csv`, `recount_pagegroups.csv`, `variants/`;
`scripts/t908_recount.py`, `scripts/t908_controls.py`, `scripts/t908_compare.py`.

Run: `cd ~/v/vr && python3 -I -B scripts/t908_recount.py DL/ivtff OUT units=compound apos=unit nolang=one name=recount_final draws=20000`
(the options give the reviewed code's conventions), then `t908_controls.py IVTFF OUT` and
`t908_compare.py results/t896/result.csv results/t908 IVTFF`.
