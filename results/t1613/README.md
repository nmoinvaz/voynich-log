# T1613: does ring text, written with no margins, show the line drift?

## Verdict: undecided (control-failed). The manuscript was not scored.

All three pairs missed the positive-control bar in IT2a (deciding) and in ZL3b (exploratory).
Fewer than 2 pairs are decidable, so by the plan's rule the verdict is undecided and no ring value
was computed. Neither H_margin nor H_load is tested by this run.

The control is not broken. The planted differences hit their target sizes (checked with 1,000
fresh draws: +.0567, +.0328, +.0383 against +.0542, +.0335, +.0389). Ring text is too short to
detect a drift the size of the paragraph lines'.

## Positive control (scored first)

Plan: `results/t1613/plan.md` (sha256 `04a440eb...dcf2`, unchanged through the run). Statistic S is
the mean position of A forms minus B forms. Position is glyphs written before the word over the
ring's glyph total. Null: 1,000 within-ring shuffles, seed 1613. Bar: planted copy above the null's
99th percentile (q99) in at least 18 of 20 draws.

IT2a (deciding). 72 ring loci, 71 with 3 or more words.

| pair | tokens A / B | planted D | null mean | null q99 | planted mean S | planted above q99 (bar 18/20) | unplanted above q99 | decidable |
|---|---|---|---|---|---|---|---|---|
| ch/sh | 322 / 134 | +.0542 | -.0021 | +.0676 | +.0534 | 6 | 0 | no |
| o/qo | 645 / 37 | +.0335 | +.0055 | +.1111 | +.0088 | 0 | 0 | no |
| t/k | 480 / 376 | +.0389 | +.0020 | +.0420 | +.0408 | 7 | 0 | no |

ZL3b (exploratory). 72 ring loci, 71 with 3 or more words.

| pair | tokens A / B | planted D | null mean | null q99 | planted mean S | planted above q99 (bar 18/20) | unplanted above q99 | decidable |
|---|---|---|---|---|---|---|---|---|
| ch/sh | 338 / 130 | +.0542 | -.0022 | +.0610 | +.0609 | 12 | 0 | no |
| o/qo | 653 / 36 | +.0335 | +.0026 | +.1011 | +.0386 | 0 | 2 | no |
| t/k | 484 / 386 | +.0389 | +.0033 | +.0428 | +.0415 | 10 | 0 | no |

The IT2a o/qo planted mean (+.0088 over 20 draws) sits well under its target because 20 draws
carry a standard error near .01. The 400-draw calibration and the 1,000-draw recheck both hit
the target.

Token counts are the tokens left after dropping first and last words, `?` and `!` words, and (t/k)
words holding both t and k. Each ring's count by form is not split further, since no manuscript
statistic was computed.

## Exploratory: how big a drift the rings could show

Not in the plan; run after the control failed and uses no ring order. For each pair, the planted
difference at which a planted copy passes q99 in 90% of 400 draws (30-step bisection, seed
`1613000 + 500 + pair`):

| pair | IT2a D for 90% | ZL3b D for 90% | paragraph D | IT2a multiple |
|---|---|---|---|---|
| ch/sh | +.103 | +.096 | +.0542 | 1.9 |
| o/qo | +.164 | +.153 | +.0335 | 4.9 |
| t/k | +.062 | +.061 | +.0389 | 1.6 |

A full-sized drift (the paragraph D) passes q99 in 29% (ch/sh), 5% (o/qo) and 49% (t/k) of
planted IT2a draws. A positive ring result would have needed a drift 1.6 to 4.9 times the paragraph
size. A null result could not have refuted the drift at paragraph size. The o/qo pair has 37
`qo` tokens, so it is hopeless on rings. The power stage ran once per dataset (not repeated).

## Reading choices made in the plan

* Ring = one locus. Rings do span loci in the transcription (an `@C` followed by `+C`: f57v.2-5,
  f67r1.5-7, f70r1.2-3, f70r2.15-18); the chain reading was planned as a not-deciding row and was
  not computed.
* Glyph units `cth ckh cph cfh ch sh` count once; `[a:b]` takes `a`; `{..}` keeps its contents;
  `@NNN;` is one glyph; `<->`, `<~>` and `,` split words.
* Words are kept in order including `?` words (for position), dropped from tokens.

## Not run

The radial (@R) statistic, the chain reading, the per-character count and the no-f57v row were
all manuscript scoring, so the control failure stopped them. The `score` stage returns early
with the verdict only.

## Commands and exit codes

Run from the worktree root. `DL` is the data folder (here `dl`).

| command | exit |
|---|---|
| `scripts/t1613_run.sh dl results/t1613` (control IT2a, control ZL3b, score IT2a, score ZL3b) | 0, 0, 0, 0 |
| same, second run into a separate folder | 0, 0, 0, 0 |
| same with PYTHONHASHSEED 0, 1, 2, 3, 4, each into its own folder | 0, 0, 0, 0 for each |
| `python3 -I -B scripts/t1613_ring_drift.py power dl results/t1613 IT2a` (exploratory) | 0 |
| `python3 -I -B scripts/t1613_ring_drift.py power dl results/t1613 ZL3b` (exploratory) | 0 |

Each ran under `nice -n 10`, at most 2 processes. Byte identity: `control_*` and `score_*` files
from the second run and from all five hash seeds match the first run's sha256 sums (spread 0).
The script sorts every collection and uses one seeded generator, so none was expected.

## Files

* `plan.md`, `control_IT2a.{txt,json}`, `control_ZL3b.{txt,json}`, `score_IT2a.{txt,json}`,
  `score_ZL3b.{txt,json}` (verdict only), `power_IT2a.json`, `power_ZL3b.json` (exploratory).
* `scripts/t1613_ring_drift.py`, `scripts/t1613_run.sh`.

## What the plan got wrong

* It set the bar at the paragraph D without checking that rings (about 2,000 words) could reach
  it. A pre-check of the null's spread against the planted size would have shown the pair was
  undecided before the run.
* The `score` stage as first written would have scored the manuscript when the control failed. It
  was fixed to stop early before any run of it.
* The plan said it would be committed and pushed before any value was judged. This sprite has no
  credentials, so the plan is unchanged on disk and its hash is recorded in each control file.

## Open leads

* A pooled test over ring text and paragraph lines, or a larger ring set, is the only way to raise power
  (a 1.6 to 4.9 times larger effect or about 3 to 24 times more tokens).
* t/k is the most powered pair (needs 1.6 times the paragraph D). A ring-only retest at that size
  could be set up with a bar of 1.6 times D, though a planted size picked after this run is
  exploratory.
