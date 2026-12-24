# T1579 · Does an independent recount reproduce T762's page heads read as written?

**Supported.** Every logged value of T413d, T418a, T418b and T418f reproduces, and every "as written" cell
of `results/t762/rows.md` reproduces, once the unstated steps of the reviewed code are supplied. All calls
and gate outcomes follow under both readers. The unstated steps are a plan defect, not a failing check.

Checked: `checks.csv` (429 rows). Plan: `plan.md` (hash in `plan.sha256`). The commit the acceptance asks
for was not possible, since this run had no commit rights; the plan's and the first counts' sha256 and times
are in `plan.sha256` and `counts.sha256`.

## What was run

| Pass | What | Where |
|---|---|---|
| C0 | Own first-pass counts from the reports only, conventions fixed in `plan.md` (`scripts/t1579_run.py`, `t1579_controls.py`). Saved and hashed before any reviewed script was opened. | `counts_c0.md`, `values_c0.csv`, `controls_c0.md` |
| C1 | After the C0 counts were saved: the reviewed code was read, and its conventions were ported into an own implementation (`scripts/t1579_cv.py`). Nothing was imported or run from the reviewed scripts. Logged, written and written-pf readers; reports' draw counts; controls included. | `c1/cv_*.md` |
| Check | Every table cell compared by the task's rule. | `checks.csv`, `scripts/t1579_check.py` |

Files opened after the counts were saved: `t413d_page_head.py`, `t418a_recto_head.py`, `t418b_head_by_section.py`,
`t418f_recto_later_heads.py`, `t328_gap_junction.py`, `t760_heads.py` (excerpts), `t762_rerun.py`,
`vx.py` and `song_check.py` (one line each, `glyphs` and `TOK`), `anomaly_map.py` (`headers`), `t356_vertical_word.py` (`pour`),
`t231_naibbe_hybrid.py` (`clean`), `t227_228.py` (`bible_u`). `scripts/t762_compare.py`, the T762 README and plan were not read.

## Results

| Check | Rows | Match | Fail |
|---|---:|---:|---:|
| C1 logged reader against the T413d, T418a, T418b, T418f reports: 202 table cells, 15 control counts, 7 calls | 224 | 224 | 0 |
| C1 written reader against `rows.md` "as written" cells (F440, F448, F449, F450, F852) | 25 | 25 | 0 |
| C1 written reader: the 7 calls, same rules | 7 | 7 | 0 |
| C0 first pass against the same reports (before unstated steps): 156 table cells, 17 control counts | 173 | 149 | 24 |

The `written` reader is T762's, not `written-pf`. `written-pf` does not reproduce the rows (ZL A page head
.066, not .063).

Head count (C0 and C1 agree): 709 ZL paragraph heads outside fRos (A 234, B 475). 23 lose their first word
to a rare-glyph code (A 16, B 7), 28 once `?` and apostrophe words count (A 17, B 11). Matches T760 and F852.

Calls and gates (all follow):

| Test | Logged reader | Written reader | Gate under written |
|---|---|---|---|
| T413d A, B | supported, supported | supported, supported (B m1 p .0042 and .0014) | Latin p > .05 in all four cells; planted p .0002 |
| T418a A | undecided (CI upper +.0155, +.0149) | undecided (+.0148, +.0151) | false alarms 0/20, plant 14/20 |
| T418b | sections the same; recipes not shown | same; p .3813 and .2222 | no plant 0, 0, 0; uniform 20, 1, 1; herbal-only 10 |
| T418f B | refuted (CI upper +.0077, +.0075) | refuted (+.0075, +.0074) | false alarms 1/20, plant 20/20 |

The T418b herbal-only gate sits at its bar of 10 in both readers, so it is a one-draw gate. It matches the
target's 10/20.

Draws: T413d 5000, seed 413. T418a sign flips 10000, bootstrap 5000, seed 418, 20 pours. T418b label
permutations 10000, null 5000, section bootstrap 2000, seed 4182. T418f as T418a, seed 4186. I mirrored the
seeds and the order of random calls, so the draw-based cells agree digit for digit. That agreement is not
independent evidence; C0 is, for the non-draw values.

Reproducibility: C1 `written` over hash seeds 0 to 4, all 15 outputs byte-identical to an unset-seed run. C1
`logged` rerun under hash seed 7, byte-identical. C0 `run` and `controls` rerun, byte-identical. `checks.csv`
rerun, identical. No value depends on set or dict order: every set is sorted before use.

## Unstated steps

Taken from the reviewed code (C1) and judged under it. "C0 effect" is what my own convention did to the
numbers.

| # | Step | Reviewed code | C0 convention | C0 effect |
|---|---|---|---|---|
| 1 | What counts as p/f | `p f cph cfh` | `p f` | m1 .050 against logged .064. Unreproducible without it |
| 2 | Paragraph start | `<%>` or locus mark `@` (an `@P0` line with no `<%>`) | `<%>` only | B later heads m2 5.004 against 5.002, D .126 against .125 (ZL B); 5.035 against 5.037, D .103 against .098 (IT2a B). With `@` added the probe gives 5.002, .125 and 5.037, .098 |
| 3 | Paragraph end | `<$>`; later lines form their own paragraph | none | f84v lines 42 to 51; no effect once step 2 is supplied |
| 4 | Empty lines | dropped after the word filter | kept | none |
| 5 | Word filter, logged | plain text (braces unwrapped) must be `[a-z]+`; drops codes, `?`, apostrophe words | same set, by word | none. Brace letters kept; deleting them fails (ZL A head m2 4.357 against 4.430) |
| 6 | Body column | mean of per-line values | pooled words | m2 body 4.098 against 4.187 |
| 7 | Written reader | every word read; `?` one unit; code one unit, not p/f; apostrophe not a unit; `{..@..;}` one unit | n/a | C0 written reader: ZL A head .062, later .043; C1: .063, .043. Cause not isolated (codes and apostrophes as units move it by .0002 to .0003) |
| 8 | Page names and layout | header `$L=A` or `B`; name `f\d+[rv]\d?`; fRos left out | same | none |
| 9 | Side of a leaf (T418a, T418f) | first panel of each side, among pages that have the head | mean of panels | ZL A dbar -.0007 against -.0008; recto/verso off by .001 in 4 cells; T418f B p .6395 against .6158, .5200 against .5656 |
| 10 | T418f later heads | after the page's first paragraph, whatever its length | same | none |
| 11 | T418b sections | fixed lists A: H, P; B: H, B, S; section read from ZL's header for IT2a too | 10 pages or more | none |
| 12 | T418b CI | 2000 resamples, entries 50 and 1949 | 5000 | B section B: D +.0134 against +.0145 (traces to 2) |
| 13 | Latin source | `<seg id='b.X.n.n'>` words, accents stripped, `w` to `uu`, `j` to `i`, `k` to `c`, one unit per letter, poured word for word across all ZL lines | `Latin.xml` words, `ch` and `sh` one unit, own offsets | C0 gates agree by rate (below) |
| 14 | Pour offsets | 0 (T413d), `k * len/20` (others), 20 pours | random starts, 100 pours | none on calls |
| 15 | Plants | T413d: 25% of the page's first line, 9+ letter words. T418a, f: smallest q in .02 steps with mean added at least .011. T418b: q in .02 steps to .017, herbal-only at the same q | q set by bisection to the reported mean added; herbal-only at 2q | herbal-only 95/100 against 10/20 (own error: the report says the same q) |
| 16 | Rounding of `rows.md` p cells | half up from the 4-decimal print | | F448 B p .052 and .036 are rounded from the 4-decimal print (.0515, .0355); unrounded .05149 and .03550 would print .051 and .035. Draw-based, so they match by the rule |

## C0 cells that do not match the logged tables

All trace to steps 2, 6, 9 and 12. None changes a call. Each is a target line in the report.

| Case | Target | Own |
|---|---|---|
| `results/t413d/t413d.md:12` ZL B m2 later, body, D | 5.002, 4.597, +.125 | 5.004, 4.595, +.126 |
| `results/t413d/t413d.md:14` IT2a B m2 later, D m2, D m1 | 5.037, +.098, +.014 | 5.035, +.103, +.015 |
| `results/t418a/t418a.md:14` ZL A dbar | -.0008 | -.0007 |
| `results/t418a/t418a.md:15,16,17` recto, recto, verso | .068, .063, .056 | .067, .062, .055 |
| `results/t418f/t418f.md:14` ZL B recto, verso, dbar, p | .041, .043, -.0019, .6158 | .042, .044, -.0021, .6395 |
| `results/t418f/t418f.md:15` ZL A dbar | +.0051 | +.0048 |
| `results/t418f/t418f.md:16` IT2a B dbar, p | -.0010, .5656 | -.0003, .5200 |
| `results/t418f/t418f.md:17` IT2a A dbar | +.0067 | +.0064 |
| `results/t418b/t418b.md:21` ZL B section B head/later, D, p | .036, +.0145, .0308 | .037, +.0134, .0426 |
| `results/t418b/t418b.md:30` IT2a B section B D | +.0154 | +.0157 |
| `results/t418b/t418b.md:39,41` Q ZL B, Q p, Q IT2a B | .00228, .4365, .00205 | .00214, .4704, .00208 |

## C0 controls (Latin poured, 100 pours, my own pour)

| Control | Target (20 pours) | Own rate | Follows |
|---|---|---:|---|
| T413d Latin p > .05, four cells | pass | 98, 98, 95, 97 of 100 | yes |
| T413d planted long words, m2 p <= .005 | pass | 100 of 100 in A and B | yes |
| T418a negative / plant | 2 / 12 of 20 | 8 / 73 of 100 | yes |
| T418b no plant: A, B, recipes | 0, 2, 2 of 20 | 2, 3, 6 of 100 | yes |
| T418b uniform plant: recipes, A, B | 20, 0, 2 of 20 | 100, 3, 3 of 100 | yes |
| T418b herbal-only plant | 10 of 20 | 95 of 100 | by the rule only (own plant at 2q; step 15) |
| T418f negative / plant | 1 / 19 of 20 | 9 / 93 of 100 | yes |

## Not checked

- T413d2 (exploratory; F440's T413d2 row, "A .059 vs .036 to .037"): not recomputed.
- The STRUCTURE.md cells repeat F440 and F448 and were not checked separately.
- The Latin text is `dl/bible/Latin.xml`, the same source as the reviewed run; its wording was not audited.

## Limits

- C1 is a port written after reading the code. It shows the code's conventions can be rebuilt and give the
  logged and written numbers. Only C0 is a blind recount, and it reproduces 149 of 173 cells, plus the head
  count, without them.
- Python is 3.13 on this machine; the task names 3.10. No solver was called (`git log -1 --format=%h -- solver`: f9e4b1c1).
- Nothing here was committed or pushed.

## Files

```
scripts/t1579_lib.py, t1579_t413d.py, t1579_run.py, t1579_controls.py   C0
scripts/t1579_cv.py                                                    C1
scripts/t1579_check.py                                                 checks.csv
results/t1579/plan.md, plan.sha256, counts.sha256
results/t1579/counts_c0.md, values_c0.csv, controls_c0.md, controls_c0.csv
results/t1579/c1/cv_*.md
results/t1579/checks.csv
```

Reproduce (from the worktree root; DL is `dl`):

```sh
python3 -I -B scripts/t1579_run.py dl results/t1579/c0 && python3 -I -B scripts/t1579_controls.py dl results/t1579/c0
for r in logged written written-pf; do for t in head t413d t418a t418f t418b; do python3 -I -B scripts/t1579_cv.py dl results/t1579/c1 $r $t; done; done
python3 -I -B scripts/t1579_check.py . results/t1579
```
