# T1561 plan: independent recount of T520 (F594)

Written and committed before any count.

## Read so far

- Issue #1164.
- `results/t520/`: `plan.md`, `control_v1.log`, `control_v1.time`, `control_v2.log`, `power.log`,
  `power.json`, `spread.log`, the keys and one row of `control.json`, the start of `control.json`.
- `results/t496/`: `plan.md`, `control.log`, `page_sd.log`, the start of `control.json`. This is
  taken as "the T496 report".
- Rows T496, T520, T1561 and findings F585, F594.
- File names (only) that mention T496 or T520 anywhere in the repo.
- Memory notes on tolerances and paths. Their index says an inherited reader drops fRos and joins
  `<~>` words, and that `clean()` keeps `?` words.

No t520 or t496 script, import or script log has been opened.

Solver commit `73d38a1c`, built with `cargo build --release`. This task does not call it.

## Data

`~/Source/voynich-log/dl/ivtff/ZL3b-n.txt`, sha256 bf5b6d4a...ccafc.

## Loader

Pages: header `$I=H`, `$L=B`, `$H` in 2, 3, 5. Lines: loci whose type starts with `P`, in file order.
`<%>` marks a paragraph's first line, `<$>` its last line.

Primary conventions (none is stated by T520):

| Step | Primary | Other values tried |
|---|---|---|
| `[a:b]` | first reading | none |
| `{...}` | keep the letters | delete them |
| `'` and `<!...>` | removed | none |
| `.` `,` `<->` `<~>` | split words | `,` joins |
| `?` | kept as a glyph | drop the word; drop the character |
| `@NNN;` | one glyph | dropped |
| glyphs | `ch sh cth ckh cph cfh` are one glyph each | every EVA character |

Anchors, all label-blind: 32 pages, 377 lines, 15105 glyphs (`page_sd.log`: 472.03125 per page), page
rate of `o` mean .1205 sd .0220, of `a` mean .0946 sd .0290. If the primary misses an anchor, the
grid above is searched and the combination that hits all anchors with the fewest changes is used. If
none does, the closest is used and said so.

## Page values

Baseline: pooled counts of the other 31 pages of the dataset being scored, so it is rebuilt from
planted text.

- o, a: cell = (paragraph-first-line flag, word position first/middle/last, previous glyph, next
  glyph, glyph position first/middle/last). Word edges are `^` and `$`. A one-word line and a
  one-glyph word count as "first". Unseen cell: the baseline's overall rate. Page value = mean of
  observed minus expected over all glyphs.
- aonly: the `a` value alone.
- slot: over `o` and `a` glyphs only, is-`a` minus the cell's share of `a` among `o` and `a`.
- raw: page rates of `o` and `a`.
- erun: maximal `e` runs inside a word, cell = (glyph before, glyph after). Page value = mean length
  minus expected.
- final: last glyph of each line's last word, cell = (glyph before it in the word, paragraph-end
  flag). Classes: glyphs with at least 3% of all 377 lines. One value per class per page.

## Test

Statistic: sum over a family's values of the squared Welch t (unbiased variances), 12 pages against
20. Null: 20,000 relabelings of 12 among 32, one fixed seeded set used for every draw.
p = (1 + #null >= obs) / 20001, with ties counted within 1e-12 relative.

## Controls

For f in 0, .01, .02, .05, .10, .20, 20 draws each. Pick 12 pages at random, then plant:

- oa: each `o` to `a` with probability f. Scored as oa, aonly, slot, raw.
- erun: each `e` run gains one `e` with probability f.
- final (v2): each line-final glyph to `m` with probability f. v1 (`r` to `m` only) is run too.
- Power: oa planting at f = .06, .07, .08, .09.

Detected is p < .01. Also p < .05 and the median p. Seeds are strings passed to `random.Random`.

Nothing labeled by hand is scored: T520 did not score it.

## Spread

Page sd (n - 1) of raw rates and of in-sample residuals (cells pooled over all 32 pages) for o, a,
e-run under: raw (no context), pos (glyph position in word), prev, prev+next, prev+next+pos. Also the
sd of the leave-page-out `a` value under the full estimator cell.

## Tolerances

- Exact values: counts of pages and lines, the class list, and sds match to the last printed digit.
- A detection count k of 20: |k_own - k_T520| <= 20 * 4 * sqrt(SE_t^2 + SE_o^2) + 0.5, with
  SE = sqrt(p(1-p)/20). If either share is 0 or 1, both SEs use
  pbar = (k_own + k_T520 + 1)/42.
- A median p: 4 * sqrt(SE_t^2 + SE_o^2) + .00005, each SE from 2000 bootstrap resamples of that
  run's 20 p values (T520's from its JSON). Where T520 saved no p values (power), own SE twice.
- A range such as "4-7": each end is checked against the matching estimator.

## Deciding rows

1. 32 pages, 377 lines, final classes g l m n r s y.
2. oa detections at f = 0, .05, .09, .10, .20: 0, 4, 16, 20, 20.
3. At f = .05: raw 1, aonly 5, slot 7 ("from 1 to 4-7").
4. Negative control at f = 0 ("0-1 of 20"): oa, aonly, slot, raw, erun, final detections.
5. `a` residual sd .006: the in-sample prev+next and prev+next+pos values, the table T520's plan
   cites. The leave-page-out value is reported beside it.
6. Gates: oa positive fails (fewer than 16 at .05), negative passes (f = 0: at most 1 at .01 and 2
   at .05), erun and final secondary controls fail. Call: control-failed.

Every other cell of `control_v2.log`, `control_v1.log`, `power.log` and `spread.log` goes into
`checks.csv` as not deciding.

supported: every deciding row matches and the gates and call follow. refuted: a deciding row fails,
with a concrete case. undecided: a check cannot run.
