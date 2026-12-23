# T1403: independent recount of T127 and T128

**Verdict: supported.** All 26 deciding checks pass, and both calls follow (T127 refuted, T128
undecided). This holds under the loader as it ran when the tasks were logged: a `{...}` group is
dropped with its letters.

## Judged values against the committed loader

| Value | Logged | Recount, logged-era loader | Committed loader |
|---|---:|---:|---:|
| A same first glyph, real | 4.9% | 4.9% | 4.7% |
| A same first glyph, shuffled | 12.3% | 12.3% | 12.2% |
| B same first glyph, real | 8.1% | 8.1% | 8.3% |
| B same first glyph, ratio | 0.56 | 0.56 | 0.58 |
| A last word's first glyph, real | 13.2% | 13.2% | 13.0% |
| A last word's first glyph, ratio | 1.22 | 1.22 | 1.21 |
| B last glyph, real | 7.5% | 7.5% | 7.6% |

The committed `scripts/vx.py` keeps brace letters. Five deciding values then miss: the real shares
in rows 1, 3, 5 and 7 above, and the B ratio in row 4. Both calls stay the same.

## Order of work

1. `plan.md` committed and pushed before any count.
2. Blind pass (`scripts/t1403_recount.py`, `first.json`) committed and pushed.
3. Then the reviewed code was read. `scripts/t1403_reviewed.py` imports none of it.

The blind pass kept brace letters, kept short pages and used seed 1403. It gave both calls. Its
real shares for A and B first glyphs (4.7%, 8.4%) did not match.

## Runs

    nice -n 10 python3.14 -I -B scripts/t1403_recount.py ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt <scratch>/first.json
    nice -n 10 python3.14 -I -B scripts/t1403_reviewed.py ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt <scratch> > <scratch>/toggles.txt

Each ran twice with exit code 0. `cmp` found `first.json`, `judged.json`, `checks.csv` and
`toggles.txt` identical between runs.

ZL3b-n.txt sha256: `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`.

Judged counts:

| Language | Pages | Lines | Adjacent pairs |
|---|---:|---:|---:|
| A | 114 | 1557 | 1443 |
| B | 82 | 2467 | 2385 |

## Unstated steps

See `unstated.csv`. The report and task rows do not say which loci count, how braces, alternate
readings, commas and rare glyph codes are read, what a glyph unit is, that pages under 4 lines and
the Rosettes page are left out, or the seed. No single alternative changes either call.

With seed 7 the judged draws repeat the reviewed ones, so the draw-based matches are not an
independent sample. The blind seed 1403 under the same conventions also passes every value
(`toggles.txt`, row `seed`).

## Text slips

- `findings.csv:126`: the F125 caveats cell starts with a stray `; `.
- `findings.csv:126`: the F125 note on kept brace letters gives only the A ratio (1.21x). Two real
  shares in `results/t127_129_092.md:13-14` also move under that loader (13.2% to 13.0%, 7.5% to
  7.6%).
- `tasks.csv:129`: "Custos-like if >= 1.5x ... refuted if < 1.1x" does not say which of the four
  measures the thresholds apply to.

No numerical slip was found in the report sections, F124 or F125.
