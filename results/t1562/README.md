# T1562: independent recount of T387

## Verdict

**supported.** All 253 deciding values match, and the gates and the call follow: `control-failed`.

The call is correct for T387's code but depends on its Pliny control. That control reads the whole
XML file, and 16,785 of its 34,190 words are book 1, the preface and table of contents. With book 1
removed, L = 3 passes the gate and the call becomes `undecided`.

## Judged rows

2,000 shuffles per text. Logged T387 used 200. Tolerances are in [plan.md](plan.md), every row in
[checks.csv](checks.csv).

| Rows | Count | Match | Largest difference / tolerance |
|---|---:|---:|---:|
| words per text | 6 | 6 | exact |
| r(k) | 204 | 204 | 0.89 |
| bump lag | 12 | 12 | exact |
| bump B | 12 | 12 | 0.51 |
| bump z | 12 | 12 | 0.36 |
| gates | 6 | 6 | same pass/fail |
| call | 1 | 1 | same |

| Text | L | Words | Lag logged / own | B logged / own | z logged / own |
|---|---:|---:|---|---|---|
| Regimen | 2 | 2,453 | 4 / 4 | 0.471 / 0.487 | 3.9 / 4.49 |
| Regimen | 3 | 2,453 | 4 / 4 | 1.170 / 1.214 | 7.0 / 7.15 |
| Bible | 2 | 34,190 | 8 / 8 | 0.071 / 0.070 | 0.7 / 0.76 |
| Bible | 3 | 34,190 | 5 / 5 | 0.076 / 0.075 | -0.2 / -0.34 |
| Pliny | 2 | 34,190 | 6 / 6 | 0.094 / 0.092 | 2.4 / 2.33 |
| Pliny | 3 | 34,190 | 6 / 6 | 0.228 / 0.222 | 4.9 / 5.33 |
| Macer | 2 | 13,595 | 4 / 4 | 0.109 / 0.111 | 0.7 / 0.69 |
| Macer | 3 | 13,595 | 6 / 6 | 0.304 / 0.289 | 2.4 / 2.04 |
| ZL | 2 | 34,190 | 9 / 9 | 0.033 / 0.032 | 0.7 / 0.60 |
| ZL | 3 | 34,190 | 10 / 10 | 0.058 / 0.060 | 1.5 / 1.69 |
| IT2a | 2 | 33,878 | 10 / 10 | 0.052 / 0.052 | 2.9 / 2.95 |
| IT2a | 3 | 33,878 | 10 / 10 | 0.106 / 0.104 | 4.7 / 4.97 |

Gates: L = 2 fails on the Regimen (z 4.49, under 5). L = 3 fails on Pliny (z 5.33, not under 3).

## Pliny control

L = 3 rows. Everything else follows T387.

| Pliny text | z | Passes (< 3) | Call |
|---|---:|---|---|
| whole XML (T387) | 5.33 | no | control-failed |
| books 1-37, body only | 6.40 | no | control-failed |
| books 2-37 | -0.99 | yes | undecided |
| books 20-27 | 1.78 | yes | undecided |
| books 20-27, no skipped word | 2.02 | yes | undecided |
| books 20-27, first-pass conventions | 2.59 | yes | undecided |

`undecided`, not `supported` or `refuted`: at L = 3, ZL has z 1.69 and IT2a 4.97.

The first pass gave 3.18 for the last row from 200 draws. 2,000 draws give 2.59 (batch sd 0.34).
Data: [pliny.csv](pliny.csv), [blind2000.log](blind2000.log).

## Unstated steps

Neither the report nor the task row states these. The judged run takes T387's convention. Each
alternative was run with 200 draws, Latin controls included ([toggles.csv](toggles.csv)).
No alternative in this table changes the call.

| Step | T387 convention | Source | Alternative | Effect of alternative |
|---|---|---|---|---|
| pages | `$L` A or B, `f<n>r/v` | t328:16,27 | all pages | ZL 34,774 words, IT2a 34,411 |
| braces | letters kept | t328:22 | braced text deleted | ZL 34,271 words; ZL L3 z 1.24 → 3.08 |
| comma | splits words | t328:22 | joins | ZL 31,753 words; ZL L3 z 3.11; Pliny L2 z 3.21 |
| `<~>` | tag dropped, words join | t328:22 | splits | ZL 34,196 words |
| Voynich unit | EVA glyph, `ch sh cth ...` | vx.py:75, song_check.py:22 | characters | ZL L3 z 2.03, IT2a 5.33 |
| final `m` as `r` | words of 2 or more glyphs | t387:30 | never; all words | ZL L3 z 1.60; no change |
| Latin words | w→uu, j→i, k→c | t231:15-18 | no folding | Macer L3 z 1.88 → 2.08 |
| pouring | one word skipped after every paragraph | t387:63 | no skip | Regimen 2,515, Macer 13,880 words; z moves up to 1.1 |
| Pliny | whole XML, `<note>` removed | t387:53-56 | see above | changes the call |
| Macer | voynich-research `vers.tsv`, header row skipped | t387:48-50 | none run | |
| Regimen | `<p>` blocks of the listed pages, latin-1 | t387:38-45 | none run | |
| Bible | `<seg>` verses, letter runs | t227_228:14-18 | none run | |
| readings | first of `[a:b]` | t328:20 | none run | |
| loci | paragraph loci; `<%>` or `@` opens, `<$>` closes | t328:18-21, t387:31-34 | none run | |
| words | `a-z` only, others dropped | t328:26 | none run | |
| z | population sd of the shuffles | t387:88 | | |
| line-end table | line order shuffled within the whole text | t387:94-97 | none run | |

The loader has not changed since T387 was logged, so no second loader is reported.

## Not deciding

* Line-end table: 8 line counts exact, 8 ratios and 8 z within tolerance.
* F394 says r(k) is flat at 1.00-1.12 in the Voynich. The minimum over lags 1-14 is 0.978, and
  T387's own table shows 0.98. The maximum, 1.118, matches.
* F394's bump lags 9-11 hold.

## Disagreements with the text

* Pliny is described as a prose negative. 49% of its words are preface and contents list.
* The pour skips a word after each paragraph. The report says one Latin word per Voynich word.
  `zip` in `pour` consumes the extra word.
* The T1562 row calls r(k) the excess over shuffles. The values are ratios.
* The report names no Macer source.

## How independent

* The first pass was written and pushed before T387's script or its imports were opened
  (f88b17d5, [blind.json](blind.json)). Its word counts did not match.
* The `$L` A or B page filter was fitted to T387's line and word totals before reading code
  ([t1562_probe.py](../../scripts/t1562_probe.py)).
* Every other convention in the table was then taken from the code. The match is therefore not
  blind.
* Seen before the first pass: the issue, T387's report, run.log and SOURCE.md, the T109 report, the
  T109, T387, T1135, T1371 and T1562 rows, F106, F394, F1226, F1453 and lines of the T1135 README.
* Notes from earlier recounts described the `lines` loader in t328, which T387 imports. Scripts
  read in earlier recounts (coords.py, fold.py, T405, t117_122.py, T056, T560) are not direct
  imports of T387.

## Method

* Observed counts are exact, checked against a brute-force pair count.
* The expected count within a paragraph is exact (fractions), so r(k) has no shuffle error.
* z is the mean of 10 batches of 200 shuffles.
* One process at below-normal priority, Python 3.10, standard library only.

## Runs

From the worktree root:

```
bash scripts/t1562_run.sh SCRATCH
python3 -I -B scripts/t1562_probe.py ../../voynich-log/dl
```

| Step | Exit |
|---|---:|
| two judged runs, `cmp` of `recount.json` | 0, 0, 0 |
| check against the report | 0 |
| negative control, words and bump lags off by one | 1 (18 rows fail) |
| variant runs and tables | 0 |
| first-pass script at 2,000 draws | 0 |

`python3 -I` ignores `PYTHONHASHSEED`, so the two judged runs used different random hash seeds.

## Inputs

voynich-research 816e49d8. `dl/` paths are in the voynich-log checkout.

| File | SHA-256 (first 16) |
|---|---|
| dl/ivtff/ZL3b-n.txt | bf5b6d4ac1e3a51b |
| dl/ivtff/IT2a-n.txt | 7f27a8b0feed8f6d |
| dl/bible/Latin.xml | 5bba9f75c06858a2 |
| dl/pliny/phi0978.phi001.perseus-lat2.xml | 113b3df1fa7efe9f |
| dl/regimen/pages.txt | 9eee13daf0836db6 |
| latin/vers.tsv | 0726ba2952ae857b |

## Recommended tasks

**Rerun T387's gate with a Pliny control from the body of the Natural History**

* What: fix the Pliny windows before any run, every non-overlapping 34,190-word window from book 2
  on. Score each at L = 2 and 3 with at least 2,000 shuffles, and judge the Voynich at any usable L.
* Why: the `control-failed` call rests on a control that is 49% preface and contents list.
* Acceptance: the plan states how windows combine before any z is computed. The report gives the
  count of windows with z ≥ 3. If any such window blocks L = 3 under that rule, `control-failed`
  stands.
* Depends on: this recount.
