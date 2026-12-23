## T1363: recount of T237

**Verdict: supported.** All 22 deciding values match T237 to the last printed digit under the
reviewed code's convention, and the call follows: A bursts, B smooth, supported. The 14
non-deciding checks on F365 and the printed control rates pass too.

| Layout | Text | Pages | Burst pages | Per 100 | Max z | Blind: burst pages, per 100, max z |
|---|---|---:|---:|---:|---:|---|
| A | Voynich | 109 | 5 | 4.6 | 4.2 | 4, 3.7, 3.8 |
| A | Pliny | 109 | 0 | 0.0 | 2.9 | 0, 0.0, 2.6 |
| B | Voynich | 81 | 2 | 2.5 | 3.2 | 3, 3.7, 3.4 |
| B | Pliny | 81 | 3 | 3.7 | 3.5 | 0, 0.0, 2.9 |

A burst pages: f1r f17r f58r f87v f96v. B: f48r f66v.

The window hybrid, Timm and jump controls were not recomputed. Their counts are as T237 prints them.

### Run

```sh
nice -n 10 python3.14 -I -B scripts/t1363_recount.py ~/Source/voynich-log/dl results/t1363
```

Exit 0 twice; counts.json, checks.csv, unstated.csv and run.log are byte-identical between the runs.
Python standard library only; no reviewed script is imported or run.

The blind first pass (commit 3d763545, `blind_recount.py.txt`, `blind_counts.json`, `blind_run.log`)
also reached "supported", with A bursts and B undecided. Its values differ from T237 in both layouts.
One earlier start of that script stopped with exit 1 before any count, on a wrong locus pattern.

### Unstated steps

`unstated.csv` gives each step, both readings and the result with only that step changed back.
The overall verdict holds in every single change.

- "B smooth" is not stable. It becomes "undecided" if Voynich tokens with `?`, `@` or an apostrophe
  are kept (B Voynich 3 pages, 3.7), or if the Pliny XML is parsed instead of stripped by regex
  (B Pliny 0 pages). Under the reviewed convention it rests on an exact tie: 2 of 81, the same as
  the window hybrid, which is the median of the smooth controls.
- MAD is taken as median |r|, not about the median of the residuals. With the usual MAD, A has
  6 burst pages (f87r added), 5.5 per 100 and max z 4.3. The calls do not change.

### Text slips and omissions

- `scripts/t237_bursts.py:3` says "1.4826 x MAD of residuals"; line 57 takes `median(abs(r))`
  without subtracting the median residual. T237's row in `tasks.csv` has the same wording.
- `results/t237.md:3` says "Pages with 50+ tokens". Shorter pages still count in the first-use
  history (`scripts/t237_bursts.py:54-55`), which the report does not say.
- `results/t237.md` does not name the Pliny books (20-27), paragraph text only, or the dropping of
  tokens with uncertain or rare signs.
- `results/t237.md` shows Timm B on 49 of 81 pages (Timm A 106 of 109) without saying why. The
  code stops when the generated text runs out.

No number in F365 or the report is wrong.
