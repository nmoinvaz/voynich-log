## T1543 plan: recount of T286 (near-the-pen copying scribe)

Written before any count. Issue #1146.

### Read before writing this

results/t286.md, results/t285.md, results/t280.md, the T286, T285, T280 and T1543 rows, F282, F287,
F288. Shared code: S79's fabriquer.py, fabriquer2.py, fabriquer3.py, batterie.py, commun.py
(`lire_ivtff`), REGLAGES.json, REGLAGES3.json, INTERVALLES2.json, scripts/mx.py, vx.py,
t275_scalefree.py, t280_s79_pages.py, and what t280 imports for `row` (features, disp, permute,
over_all). Not read, imported or run: t286_near_pen.py, any t285 script, any T286 log.

### Parse steps

1. Voynich B: `batterie.voynich("ZL", "B")` from the research checkout (S79's loader). It keeps the
   letters inside `{...}`.
2. Layout and master list: `fabriquer.section("B", 200)` with REGLAGES.json (S79 v1 settings).
3. Scribe: my own copy of `fabriquer.fabriquer` with `fabriquer.retoucher` (v1 edits; fabriquer3 is
   not imported, since importing it replaces the edit function) and two changes:
   - In-page copy (the `page` route only): d >= 1 geometric with mean L words,
     d = 1 + floor(ln(1 - u) / ln(1 - 1/L)); source index = words on the page so far - d, clipped to
     the first word. L uniform keeps S79's uniform draw. The line-above, left-neighbor and
     "in sequence" routes stay as S79 wrote them.
   - Fallback (no source copied): if a previous page exists, with probability v a word drawn
     uniformly from all its words; else the master list.
4. Check of the copy before the grid: with L uniform and v 0 it must give the same text as
   `fabriquer.fabriquer` on seed 11. Stop if not.
5. Each text: `t280_s79_pages.row` (page style over pages >= 30 words, share > 2, medians, D at
   24..6,144, rise = D(6144) - D(384)).
6. Voynich rows: as is, and page order shuffled with `random.Random(3)` (t280). Control as T280:
   rise >= .15 and shuffled |rise| < .07.
7. Grid on seed 11: L {20, 60, 180, uniform} x v {.7, .8, .9}. Score = sum over the nine D of
   (D - D_target)^2 + ((style - style_target) / style_target)^2. Fit = lowest score.
8. Recovery: target = the text at L 60, v .8, seed 99; same score against the seed-11 cells. PASS if
   both parameters are within one grid step (L order 20, 60, 180, uniform).
9. Test at the fit on seeds 12, 13, 14. Per seed: style within 25% of the Voynich's; rise within .10;
   D at 24, 384 and 6,144 all within .10. Supported call if each holds in >= 2/3 seeds.
10. S79 measures: `batterie.mesurer` (graine 1, N_MEL 30) plus `mots_existants` and
    `formes_existantes` against the set of Voynich B words; a miss is a value outside
    INTERVALLES2.json B (13 measures). Test seeds under PYTHONHASHSEED 0..4, since
    `batterie.sens` walks a set.

### Run

Standard library, one process, `nice -n 10`. Command form:
`env -i PYTHONHASHSEED=0 python3.14 -B -P -s`, not `-I -B`: `-I` ignores PYTHONHASHSEED, so the
set order in `batterie.sens` would change between the two runs. `-P -s` and `env -i` give the rest
of the isolation. One seed is timed first; report if the whole would pass 2 hours. The whole run is
done twice and compared with cmp.

### Two sets of counts

The first counts follow this plan and are committed and pushed before T286's code is read. Then
every step T286's code takes that this plan or the report leaves open goes into unstated.csv, and
the recount is rerun under T286's convention. The verdict is judged on that rerun. Both are kept.

### Tolerances

SE_t comes from T286's printed values, SE_o from mine. Half = half the last printed digit.

| Value | Tolerance | Decides |
|---|---|---|
| Voynich rows (both) | exact at printed digits | yes (as-is row) |
| Fit (L, v) | exact | yes |
| Recovery control | PASS (within one step); "exactly" also reported | yes |
| Test seed values, each seed: style, rise, D at 9 lengths, misses | 4 sqrt(SE_t^2 + SE_o^2) + half, SE = sample sd over seeds 12..14 | style, rise, D(24), D(384), D(6144), misses |
| Test means over seeds 12..14, same values | same, SE = sd / sqrt(3) | same columns |
| Pass counts out of 3 (style, rise, curve) | shares, binomial SE; pooled SE where a share is 0 or 1; half = 0 | no; the >= 2/3 outcome decides |
| Seed-11 cells and planted row: style, rise, D | as a single seed, SE = sd over test seeds 12..14 | no (F288 quotes the fit cell's curve: reported) |
| Missed measure names | each name F288 gives is missed in >= 1 of my seeds | no |
| Medians, share > 2 | as their row | no |

The pooled formula is pbar = (hits_t + hits_o + 1) / (n_t + n_o + 2), SE = sqrt(pbar (1 - pbar) / n).

### Decision rule

supported: every deciding value matches, the Voynich control and the recovery control PASS, the fit
is L 60 v .8, and the call (drift matched, S79's measures broken, i.e. more than 2 misses per seed)
follows. refuted: a deciding value fails, with the concrete case. undecided: a check cannot run.
