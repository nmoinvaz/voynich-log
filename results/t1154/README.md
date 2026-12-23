# T1154: independent rebuild of T465's quire, sheet and hand map

**Verdict: refuted** under the fixed rule, on one cell. Every count, hand string, allocation and
partition target matches. One stored field does not: T465's `layout.json` lists the language set of
sheet f58/f65 as `["A", "None"]`. The rebuild gives `["A"]`. A missing `$L` is unknown, and T465
wrote it as the string `"None"` (`str()` of a null in `scripts/t465_bifolio.py:82`). The example is
`results/t465/layout.json:376`. No number in F562 depends on that string.

F562 stays control-failed (read from the stored `t465.json`, not recomputed).

Ordering note: the sprite has no credentials and committed nothing. The plan and gate were fixed
before the data run; `gate_hash.txt` holds their sha256 and a UTC time. The coordinator commits.
The library was edited after the gate and the first data run (see Amendments).

## Result

| Target | Stored | Rebuilt | Match |
|---|---|---|---|
| Raw header panels, D E F G H Q | 82 | 82 (16, 16, 16, 16, 8, 10) | yes |
| Text-eligible (P locus) panels | 80 | 80 (16, 16, 16, 16, 6, 10) | yes |
| Quire bounds from all headers | | 25-32, 33-40, 41-48, 49-56, 57-66, 93-96 | |
| Sheets with text | 4, 4, 4, 4, 2, 2 | 4, 4, 4, 4, 2, 2 (20) | yes |
| Nominal sheets (H has 3 empty) | | 4, 4, 4, 4, 5, 2 | |
| Hand strings | 1211, 2211, 5121, 1211, 53, 13 | same | yes |
| Distinct allocations, enumerated | 4, 6, 12, 4, 2, 2 | same, equal to multinomial | yes |
| Pooled | 4,608 | 4,608 | yes |
| Retained sheets single-hand | 20 of 20 | 20 of 20 | yes |
| Mixed before filtering | f57/f66 only | f57/f66 only | yes |
| f57v | H=1, excluded | H=1, excluded; f57r, f66r, f66v H=5 | yes |
| f58r, f58v | H=3, L=A | H=3, L=A | yes |
| f65r, f65v | no L; f65r excluded | no L; f65r excluded, f65v retained (H=3) | yes |
| Quire Q hand 3 | B | B on all six hand-3 panels | yes |
| f95 | four panels | f95r1, r2, v1, v2, all H=3 L=B, sheet 94/95 | yes |
| H and L partitions agree | 5 of 6, F exception | 5 of 6, F exception | yes |
| Stored sheet pairs (20) | | pair set, page set, hand, flag, section set equal in all 20 | yes |
| Stored language set | | equal in 19 of 20 | **no** (H 58/65) |
| Stored relabelings per quire | 4, 6, 12, 4, 2, 2 | same | yes |
| F562 control flag | false | false (stored) | yes |

138 checks, 1 failure. `checks.csv` lists the failing case with its file:line.

Hand to language by quire (report; no global map): hand 1 is A in D, E, F, G, Q. Hand 2 is B in D, E,
F, G. Hand 5 is B in F and H. Hand 3 is **A in H** and **B in Q**. In F hands 2 and 5 are both B, so
the L partition is coarser than the H partition there. In H, 5 of 6 retained panels carry both tags.

## Where T465's text disagrees with the headers

Both points are T1147's and both are confirmed here. Neither changes a count.

1. `results/t465/plan.md:38` calls hand 3 Currier B. It is A on f58r and f58v (quire H) and B in Q.
2. `results/t465/plan.md:16` says all 20 bifolios carry one hand. True only after dropping f57v
   (H=1, no P locus) from the f57/f66 sheet. Before filtering that sheet is mixed.

## Unstated steps (plan defects, not failing checks)

Conventions taken from `scripts/t465_bifolio.py`, read after the recount.

| Step | Rule says | Reviewed code | Used here | Changes a number? |
|---|---|---|---|---|
| Text-eligible panel | "P loci" | has paragraph words from `zl_lines` | at least one P-type locus | no, both 80 |
| Quire bounds | all headers | min and max leaf over tagged headers | same | no |
| Mirror | lo+hi-leaf | same | same | no |
| Modal tie | not stated | arbitrary (Counter order) | error on a tie | no ties occur |
| Disagreement flag scope | not stated | over retained pages | retained; raw mixing reported apart | no |
| Missing L in a set | unknown, not filled | string `"None"` joins the language set | dropped | **yes: the one miss** |
| Section set | not stated | `str($I)` over retained pages | same; no missing `$I` | no |
| Sheet with no retained panel | not stated | absent from the layout | skipped in hand string | no |
| Jointly tagged unit | retained panels | not computed in code | panel level | no |
| Glyph units, apostrophes, `[a:b]`, `{..}`, commas, `<->`, `<~>` | | | not read; layout only | no |
| `fRos` | | | header Q=N, outside scope; listed by C00b | no |

## Amendments after the gate (labeled)

After the gate and a first data run (`run_first_unamended.log`, 137 checks, 2 failures), two reporting
changes were made to `t1154_layout.py`. No target logic changed.

- C00 expected every header to match the regex. `fRos` does not, and is tagged Q=N. C00 now fails only
  for unmatched headers tagged to D to Q. This was the first run's second failure.
- The failing-case pointer now names the field line (`layout.json:376`), not the sheet's first line.

## Files

- `plan.md`, `gate.log`, `gate_hash.txt` (before data), `post_run_hash.txt` (after amendments)
- `checks.csv`, `run.log`, `layout.json` (rebuilt map), `run_first_unamended.log`
- `scripts/t1154_layout.py`, `scripts/t1154_gate.py`

Two data runs and two gate runs gave byte-identical output (`cmp`). No Monte Carlo draws. Python 3
standard library only, one process at nice 10, about 0.1 s.

## Open leads

- Rewrite the F562 evidence note to say the language set of f58/f65 is `{A}` plus one unknown panel.
- A fix to T465's layout writer (`str(None)`) would make the layout.json match this rule exactly.
- The hand-language tie holds in 5 of 6 quires only because hand 3 flips between H and Q; quire F is
  the only place hand and language can be told apart, with two sheets per hand.
