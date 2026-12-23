# T1668 plan: independent recount of T1661

Issue #1271. Base 5e329048. Python 3.10 standard library, one process, below-normal priority.
Written and pushed before any count.

## What has been read

- Issue #1271, `results/t1661/README.md` and `plan.md`, `results/t1607/plan.md`,
  `results/t1600/plan.md`, the T1661 and T1607 rows, and `results/t442/t442b_tables.json`.
- No T1661 CSV and no t1661, t1607, t1600 or t442 script, in this session.
- A markup survey of the three input files (locus types, tags, characters). No line, twin or
  position count.
- Exposure: I recounted T1652 (T1658) and wrote T1615 and T1640, which share T1607's twin rule.
  My memory notes from T1041 and T1051 record conventions of `scripts/t442_ivtff.py`, which
  T1600 lists as an input. That file was read in an earlier session, so the loader is not fully blind.

## Inputs

| File | SHA-256 |
|---|---|
| `dl/ivtff/ZL3b-n.txt` | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| `dl/ivtff/IT2a-n.txt` | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `dl/ivtff/GC2a-n.txt` | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `results/t442/t442b_tables.json` (committed blob) | `688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f` |

The loader is the committed one the plans describe: letters inside braces are kept.

## Order

1. Push this plan.
2. Run `scripts/t1668_recount.py` under the conventions below. Push its outputs (blind pass).
3. Only then read the T1661 CSVs, its scripts and what they import. Adopt any unstated convention
   found there, list it in the unstated-steps table, and judge under it.

## Conventions taken before any count (the text leaves them open)

| # | Step | Choice |
|---|---|---|
| U1 | `[a:b]` | first reading, before the `?`/`!` test |
| U2 | tags | `<->`, `<~>` split words; all other `<...>` are deleted |
| U3 | empty piece between separators | not a word, not a dropped slot |
| U4 | `@nnn;` | ZL/IT: stays in the word. GC: one unit, not in the table, so the word drops |
| U5 | GC unit not in the table | renders `?` |
| U6 | eligible line | 4 or more kept words in that reading; "common" is the key intersection |
| U7 | "no dropped slots" | none of the three readings dropped a word on the line |
| U8 | t/k twins | each `t` of a word in turn replaced by `k` |
| U9 | D | twins with both forms present; family D weighted inside the family |
| U10 | shuffle order | lines in IT2a file order, coefficients sorted ascending, one `Random(1661)`, only varying lines shuffled |
| U11 | 99th percentile | 9900th smallest of 10000 (T1600's rank rule) |
| U12 | sample SD | divisor n - 1 |
| U13 | plant | one `random()` per pair of unequal coefficients, after the line's shuffle |
| U14 | fifth | `min(4, 5*i // (n-1))` |
| U15 | twin slot | inner IT2a slot holding a member of any selected twin |
| U16 | forms table | the lone reader's word against each membership of the IT2a word |

## Deciding rows and tolerances

Deciding: every number printed in T1661's `README.md`, and the forecast table of its `plan.md`,
plus the two gate outcomes and the call. CSV cells that neither file prints are reported, not deciding.

Exact, equal at the last printed digit:

- line, twin, membership, slot and disagreement counts, the sample, fifth and forms tables
- 1618 lines, 5425 agreed memberships, 1342 varying lines
- every D, ratio and share (exact rationals), the no-dropped-slot rows
- the exact null SD .00649391 and the disagreement rates

Draw-based, within 4 SE of the difference plus half the last printed digit:

| Value | SE of each run | Draws |
|---|---|---:|
| null mean -.00005270 | SD / sqrt(n) | 10000 |
| sample SD .00655001 | SD / sqrt(2n) | 10000 |
| 99th percentile .01489369 | sqrt(.99 x .01 / n) / normal density at z = 2.326 / SD | 10000 |
| forecast 9991/10000 | pooled binomial | 10000 |
| planted passes 20/20 | pooled binomial | 20 |
| planted mean D .03620 | sample SD of the planted D / sqrt(20) | 20 |
| agreed p 1/10001 | pooled binomial | 10000 |

Pooled binomial: pbar = (hits_T + hits_own + 1) / (n_T + n_own + 2), SE = sqrt(pbar(1-pbar)/n),
tolerance 4 x sqrt(SE_T^2 + SE_own^2) plus half a count of the last printed digit.
If the reviewed code runs a different draw count, its count replaces the one above.

Gates, judged on my own run and also required to agree: forecast at least 97%, control at least 18/20.
A gate within the tolerance above of its bar is reported as such.
Call: T1661's rule (p < .01 and share >= .75 supports; share < .25 or p > .05 refutes; else mixed).

## Verdict

supported if every deciding value matches and both gates and the call follow; refuted if one
fails, with a concrete case as file:line in `checks.csv`; undecided if a check cannot run.

No decoding of the manuscript. Two full runs (hash seeds 0 and 1) must be byte-identical.
