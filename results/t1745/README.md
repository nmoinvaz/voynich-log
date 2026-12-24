# T1745: recount of T316 (first glyphs of consecutive lines)

**Verdict: supported.** Under the loader T316 actually used (brace letters kept), every deciding value reproduces to
its last printed digit, planted runs included. One control, the T310 scribe negatives, could not be rebuilt here (see
Limits). Commit and push not done (no credentials).

## Commands (exit codes 0)
```
cd <checkout>
nice -n 10 python3 -I -B -u scripts/t1745_recount.py dl results/t1745        # blind pass, own conventions
nice -n 10 python3 -I -B -u scripts/t1745_reviewed.py dl results/t1745       # after reading scripts/t316_acrostic.py
PYTHONHASHSEED=0..4 python3 -B -u scripts/t1745_reviewed.py dl OUT           # hash-seed spread
```
Two blind runs: `blind.csv`, `grid.csv`, `run.txt` byte-identical. Reviewed script under PYTHONHASHSEED 0 to 4:
`reviewed.csv` and `reviewed_run.txt` byte-identical to the saved ones (no value depends on set or dict order).
The data file `dl/ivtff/ZL3b-n.txt` is byte-identical to `voynich_20261028/data/ZL3b-n.txt` that T316 reads.

## Order of work
1. `plan.md` written (tolerances, deciding rows) before any count.
2. Blind pass (`blind.csv`, `grid.csv`, hashes in `blind.sha256`) from the report and task row only. Positive
   control passed first (planted z >= 3 in all 80 runs), stand-in negatives passed, then the manuscript was scored.
3. Blind result: z within tolerance for 2 of 4 manuscript rows (A acrostic, B telestich), but pair counts (A 994, B 1,304 against 1,028 and 1,345) and
   MI failed in all 25 convention cells (`grid.csv`). Cause: unstated paragraph and word conventions.
4. Only then `scripts/t316_acrostic.py`, `scripts/t130_133.py zl_lines` and `scripts/song_check.py` TOK were read.
   `scripts/t1745_reviewed.py` re-implements their conventions without importing them.

## Result (reviewed conventions, braces kept; target = results/t316.md)
| Row | Own | Target | Match |
|---|---|---|---|
| A acrostic pairs / MI / null / z | 1,028 / .4298 / .3523 / 6.71 | same | exact |
| B acrostic | 1,345 / .3843 / .3090 / 7.70 | same | exact |
| A telestich | 839 / .4055 / .4111 / -0.45 | same | exact |
| B telestich | 1,101 / .4150 / .4087 / 0.65 | same | exact |
| Planted A clean / 20% unchanged, acrostic | 1,044 .6815 .3340 z 21.71 / 1,033 .5014 .3371 z 10.84 | same | exact |
| Planted B clean / 20%, acrostic | 1,456 .5708 .2606 z 26.52 / 1,420 .4062 .2602 z 13.01 | same | exact |
| Planted A telestich clean / 20% | 1,044 .6815 .3340 z 21.71 / 1,022 .5151 .3369 z 12.52 | same | exact |
| Planted B telestich clean / 20% | 1,428 .4604 .2253 z 25.22 / 1,380 .3483 .2393 z 10.96 | same | exact |
| Gates | planted 8/8 z >= 3; Voynich A and B acrostic z >= 3, telestich not | same | follows |
| Negatives (stand-in) acrostic / telestich >= 3 | 0/20 / 0/20 (max z 1.67 / 2.14) | 1/20 / 0/20 (max 3.93 / 2.61) | gate passes; max z not comparable |

The reviewed script uses the T316 seeds (7, 8, 9) and 500 draws, so draw-based values match exactly, not just within
tolerance. All 33 deciding rows in `checks.csv` pass.

## Loader
Logged values reproduce only with brace letters kept (`{ck}` becomes `ck`). With letters deleted (the loader before
T796) the counts differ: A acrostic 1,027 pairs, MI .4248, z 6.83; B 1,351, .3906, 8.75; A telestich 842; B 1,103
(`reviewed.csv`, rows `del`). Those fail the exact rows, so T316 ran with the committed loader, not the old one.

## Unstated steps (plan defects, not failures)
| Step | T316 code | My blind guess | Effect |
|---|---|---|---|
| Words | only all-a-z words; others dropped, `<->` and `,` split words | line symbol None if the first or last word has other characters | lines kept or dropped |
| Lines | a line with no usable word is removed from the sequence | kept as None | changes who is adjacent |
| Paragraph start | `<%>` in text or locus `@` (not `*`) | `<%>` through `<$>` | line counts |
| First-line drop | only when a start flag was seen; a run with no flag (new page) keeps its first line | always dropped | +pairs |
| Paragraph end | no end flag; page change ends it | `<$>` | pairs |
| Minimum size | paragraphs of fewer than 2 lines removed | none | none |
| Page and locus regex | `f\d+[rv]\d?`, locus `\.(\d+),[@+*=~&]?P\w?` | any P locus | lines |
| `[a:b]` | first reading | first | none |
| Braces | letters kept | deleted (as the task hint said) | see Loader |
| z sd | sample sd (n-1), 500 draws, seed 9 (planted 7, 8) | population sd | z |
| Planting | rank r maps to glyph r mod n; start and noise from one RNG per run | same rule, 10 seeds | exact only with the seeds |
| Plan wording | "T310 scribe B pages" is a pointer to scripts and settings not in the report | stand-in | negatives |

## Limits
- Negatives: `scripts/t316_acrostic.py:75` imports `fabriquer`, `fabriquer2`, `fabriquer3` from
  `research/2026-12-19-fabrication`, which is not in this checkout, so the T310 scribe could not be run. The stand-in
  (B lines with first or last glyph redrawn independently) passes the gate; target max z 3.93 and 2.61 is neither
  confirmed nor refuted. The gate outcomes (1/20 and 0/20 at z >= 3, each <= 2/20) are taken as printed.
- T316's own caveat stands (F319): the negative has no local style at line starts. Not tested here.
- The recount shows the numbers follow the stated rule; they do not say the link is an acrostic (F324, F325).

## Files
`plan.md`, `blind.csv`, `grid.csv`, `run.txt`, `blind.sha256`, `reviewed.csv`, `reviewed_run.txt`, `checks.csv`,
`final.sha256`; `scripts/t1745_recount.py`, `scripts/t1745_reviewed.py`.
