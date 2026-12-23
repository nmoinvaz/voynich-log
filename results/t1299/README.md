# T1299 · Independent recount of T620's k/t drift in hand 2

**Verdict: supported.** Under the reviewed code's parse convention, every deciding value of F690's
ZL3b-n row matches (18 of 18). Under the blind reading, 4 of 18 deciding values fail, all from one
unstated step (the glyph unit of a slot). That is a plan defect, not a failing check.

Hypothesis, rule and tolerances: [plan.md](plan.md) (sha256 1068fad6…96b0, written before any count).
Not committed: this runner has no credentials, so the order is shown by `blind_sha256.txt`.

## Order of work
1. Read only results/t620/plan.md, README.md, t620.md and F690. STRUCTURE.md was left unread
   because it cites T383.
2. Wrote `scripts/t1299_recount.py` (standard library, own parser) and ran the blind reading once.
   Counts frozen in `blind_counts.json`, `blind_checks.csv` (hashes and time in `blind_sha256.txt`).
3. Only then opened `scripts/t620_drift.py` and its imports (`t383_hands2`, `t383_hands`,
   `t383_context`, `t328_gap_junction`, `song_check`) to read their conventions. Nothing was imported
   or run from them. T620's and T383's logs were not opened.
4. Added the `reviewed` convention to my script and reran. Rerunning `blind` gives a byte-identical
   `blind_counts.json`.

## Results (ZL3b-n, reviewed convention)
| Deciding row | T620 | Mine | Match |
|---|---:|---:|---|
| pages / leaves / slots / gaps | 46 / 22 / 3662 / 15 | 46 / 22 / 3662 / 15 | yes |
| half ratios | .73 / 1.14 | .73 / 1.14 | yes |
| best gap | f75v / f76r | f75v / f76r | yes |
| t O/E before / after | .735 / 1.117 | .735 / 1.117 | yes |
| order p, 9,999 draws | .0533 | .0503 (3 SE = .0066) | yes |
| eligible Q / I / either | 3 / 2 / 4 | 3 / 2 / 4 | yes |
| nearest distance Q / I / either | 1 / 0 / 0 | 1 / 0 / 0 | yes |
| location p Q / I / either | .4667 / .1333 / .2667 | 7/15 / 2/15 / 4/15 | yes |

Not deciding, all matched too:
- The 15 gap rows (ratios, scores, quire and section labels) match exactly in ZL3b-n and IT2a-n.
- IT2a-n: 3659 slots; order p .0468 against T620's .0494 (both under .05, both above .01).
- Order p from a larger run (99,999 draws): ZL3b-n .0514, IT2a-n .0467. It does not decide.
  T620's .0533 is 1.4 of its own standard errors above .0514, so the draw noise explains the gap.
- Controls, own seeds and own code: planted hits 20/20 and false positives 0/20 in both sources.
  The artificial five-gap check gives 1/5 and 3/5.

The order p depends on Monte Carlo draws. Every other deciding value is exact and deterministic.
Two runs of every script are byte-identical (`counts_*.json`, `checks.csv`, `ablation.csv`).

## Blind reading (before the reviewed code was opened)
Slots 4037 against 3662. Best gap, half ratios, gap count, and all location rows still matched.

| Failing deciding row | Mine | T620 | Where |
|---|---:|---:|---|
| slots | 4037 | 3662 | t620.md:14 |
| t O/E before best gap | .734 | .735 | t620.md:31 |
| t O/E after best gap | 1.121 | 1.117 | t620.md:31 |
| order p | .0404 | .0533 | t620.md:14 |

The same 4 rows fail in IT2a-n at t620.md:44 and :61 (not deciding). `checks.csv` lists every row
for both conventions (`convention` column). No row fails under `reviewed`.

## Unstated steps
Each step is absent from plan.md, README.md and t620.md. "Slots moved" comes from `ablation.csv`
(exploratory, labeled after the fact): the step changed alone from the blind reading, ZL3b-n slots 4037.

| Step | Blind reading | Reviewed code's convention | Slots, step changed alone |
|---|---|---|---:|
| Glyph unit for a slot ("k and t collapsed", "T383's loop slots") | every letter k or t, including inside cth and ckh | units cth ckh cph cfh ch sh; only a bare k or t is a slot; cth and ckh are other glyphs | 3667 |
| Frame and slot index | word with each k/t as K; index = which K | tuple of glyph units; index = glyph position. Same grouping | 4037 |
| `<~>` | word break | removed, so the neighbors join | 4030 |
| `<->` | word break | word break | 4037 |
| Apostrophes (`{c'y}`) | dropped from the word | the word is dropped | 4034 |
| Words with `?` or `@NNN;` | dropped | dropped (any non `[a-z]` word) | 4037 |
| `[a:b]` | first alternative | first alternative | 4037 |
| `{x}` | keep x | keep x | 4037 |
| Comma | word break | word break | 4037 |
| Paragraph lines | locator type containing P | `[@+*=~&]?P\w?` | 4037 |
| Language and hand | page header `$L=B`, `$H=2` | same | 4037 |
| Leaf, book order | folio number; file order within a leaf | folio number; side and panel within a leaf | 4037 |
| Page halves | first 23 / last 23 pages | same | 4037 |
| Draw RNG and seeds for the main test | plan names no seed for it | seed 620 | n/a |

Reading the table:
- The glyph unit moves 370 slots and is the main defect. "k and t collapsed" is ambiguous, because
  `cth` and `ckh` contain a t or k letter.
- `<~>` joining accounts for the last 5 slots (3667 to 3662).
- Combined, the two steps give exactly 3662. No other step changes a count.
- The slot count 3662 is hard-coded as a check in T620's script, so a reader who parses differently
  would hit a stop there. The plan does not say so.

## Other observations (not deciding)
- The plan's planting rule fixes p = .70 and the lower-median gap, but not whether the middle gap's
  first leaf or last leaf starts the t side. My own reading (first leaf after the cut) gives 20/20.
- Even a perfect coincidence cannot reach the location bar here: the smallest possible p is 2/15 (I),
  3/15 (Q), 4/15 (either). T620 says so, and the recount confirms it exactly.
- IT2a-n and ZL3b-n differ by 3 slots; both put the strongest split at f75v/f76r.
- Python 3.13 here, not the 3.10 named in the task. The scripts use only the standard library.

## Files
- `plan.md`, `blind_counts.json`, `blind_checks.csv`, `blind_sha256.txt`
- `counts_blind.json`, `counts_reviewed.json`, `checks_blind.csv`, `checks_reviewed.csv`, `checks.csv`
- `ablation.csv` (exploratory)
- `scripts/t1299_recount.py`, `scripts/t1299_ablate.py`, `scripts/t1299_merge.py`

Reproduce, from `~/w902`:

```sh
nice -n 10 python3 -I -B scripts/t1299_recount.py dl/ivtff results/t620 results/t1299 blind
nice -n 10 python3 -I -B scripts/t1299_recount.py dl/ivtff results/t620 results/t1299 reviewed
nice -n 10 python3 -I -B scripts/t1299_ablate.py dl/ivtff results/t1299/ablation.csv
python3 -I -B scripts/t1299_merge.py results/t1299
```
