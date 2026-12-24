# T1709 · Independent recount of T850

**Supported.** An independent stdlib recount from the ivtff files reproduces every deciding T850 value
to the last printed digit. Gate outcomes and the call follow. Python 3.13 standard library only
(task named 3.10; no 3.10-only feature used). Script: `scripts/t1709_recount.py`; run
`nice -n 10 python3 -I -B scripts/t1709_recount.py dl results/t1709` (about 80 s).
Tolerances were written to [plan.md](plan.md) before any count.

## Deciding rows (parity 0, T850 first two rows)

| Reading | Quantity | Mine | T850 | Result |
|---|---|---:|---:|---|
| IT2a | pages / paragraphs / pairs | 12 / 18 / 112 | 12 / 18 / 112 | exact |
| IT2a | S / E / reduction | 2.911 / 3.832 / 24.05% | 2.911 / 3.832 / 24.05% | exact |
| IT2a | p (9,999 shuffles, 0 at or below observed) | .0001 | .0001 | pass (pooled SE rule) |
| ZL3b | pages / paragraphs / pairs | 12 / 18 / 114 | 12 / 18 / 114 | exact |
| ZL3b | S / E / reduction | 2.816 / 3.802 / 25.93% | 2.816 / 3.802 / 25.93% | exact |
| ZL3b | p | .0001 | .0001 | pass |

Descriptive parity 1 also matches exactly (IT2a 12/17/100, 2.930, 3.591, 18.40%; ZL3b 12/18/108,
2.880, 3.523, 18.27%). My ZL3b parity-1 p is .0002 (one shuffle at or below observed) against .0001,
inside tolerance .00045.

## Gate (100 trials per arm, 999 shuffles; my own random.Random streams, not PCG64)

| Reading | Arm | Mine | T850 | Bar | Result |
|---|---|---:|---:|---|---|
| IT2a | independent | 4 | 2 | <=10 | pass |
| IT2a | one-step | 3 | 0 | <=10 | pass |
| IT2a | slow plant | 100 | 99 | >=80 | pass |
| ZL3b | independent | 0 | 4 | <=10 | pass |
| ZL3b | one-step | 1 | 0 | <=10 | pass |
| ZL3b | slow plant | 99 | 100 | >=80 | pass |

Draw counts match the reviewed code (read after blind.csv was saved): 9,999 final shuffles, 999 per
trial, trials 1 to 100. Tolerance is 4 pooled SEs plus half a digit (see blind.csv).

## Upstream anchors (loader validation)

T841 pooled (paragraphs 258, pairs 1,628/1,588, S, E, reduction, short omitted 452/486, empty 0) and
T849 clear (23 pages, 47/48 paragraphs, 341/339 pairs, S, E, reduction) all match exactly under the
loader below. Result: 61 of 61 checks pass in `blind.csv`/`checks.csv`; no failing case.
Output is byte-identical across two runs and PYTHONHASHSEED 0 to 4 (nothing depends on set or dict order).

## Loader and unstated-steps table

The T850, T849 and T841 plans leave these steps unstated. Convention found by matching T841 and T849
anchors only (T850 held out, so its match is an independent check), then confirmed in the reviewed code.

| Step | Convention that reproduces | Notes |
|---|---|---|
| Glyph units | cth ckh cph cfh ch sh one glyph; other letters one | per-letter counting (U0) fails |
| Word joining | words of a line are joined with no separator before gluing into glyphs (J1), so word-final c or s plus word-initial h makes one glyph | only IT2a T841 rows depend on it (S 2.938 vs 2.936 without); T849 and T850 rows identical either way. Plan defect |
| `{...}` (ZL3b) | letters kept, braces dropped | the logged "letters deleted" loader does not reproduce; the post-T796 loader does |
| `[a:b]` | first alternative | |
| `@NNN;` | one glyph | |
| `?` | one glyph each | |
| Apostrophe `'` (ZL3b, inside `{c'y}` etc.) | one glyph | dropping it gives ZL S 2.911 vs 2.916. Plan defect |
| Commas | word separator; no effect | |
| `<->`, `<~>`, `<!...>`, `<@H=n>` | removed / separator; no effect on counts | marks `<->` or `<~>` anywhere in a paragraph take it out of clear |
| fRos | excluded | including it gives 456 short omitted, not 452 |
| Page map | $L=A or B from ZL3b for both readings; clear = $I of T or S | T846 definition; plan states "clear" only by reference |
| Paragraph breaks | page change, `<%>`, or after `<$>`; P-type loci only | |
| Interior positions | 1-based, position 1 = paragraph line 2 | README says "beginning with the second line"; plan says "positions 1, 3, 5" |

`variants.csv` lists all 128 loader variants with T841, T849 and T850 numbers. The first run (before
steps J and apostrophe were added, see plan Amendment 1 and 2) is `first_blind.csv`: 3 failures, all
T841 IT2a anchor rows at results/t841/README.md:15, none in a deciding row.

## Caveats

* Gate counts and the final p rest on my random draws, not T850's PCG64 streams. They match under
  the declared SE rule, not draw for draw.
* Amendments 1 and 2 are exploratory loader steps added after seeing anchor mismatches. They change
  no decision value: the IT2a deciding rows matched exactly under the default loader from the first run.
* Reduction and p show T850's numbers follow from its rule. They say nothing about cause.
