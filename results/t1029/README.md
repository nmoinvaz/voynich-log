# T1029 · Independent recount of T862's plume and loop disagreements

**Supported.** Recomputed without T862's code, the pages, site counts, disagreement counts and expectations
all reproduce exactly, in all four samples, under the reviewed parse convention. The upper p reproduces to
six decimals. The plan alone does not fix that convention. Five unstated steps each move a reported count
when changed (table below).

## Reproduction

| Sample | Pages | Plume dis / sites | Loop dis / sites | Expected plume | Upper p | Reported |
|---|---:|---:|---:|---:|---:|---|
| A+B | 196 | 42 / 9,393 | 58 / 9,218 | 49.77 | .955445 | same |
| A | 114 | 24 / 3,460 | 14 / 2,476 | 21.24 | .223336 | same |
| B | 82 | 18 / 5,933 | 44 / 6,742 | 28.53 | .998145 | same |
| A+B, no comma in either | 195 | 25 / 6,548 | 41 / 6,343 | 33.19 | .986956 | same |

Pooled coverage under the deciding reading: 4,024 keys; 1 without a unique pair (ZL3b-n.txt f106r.29); 1,145
unequal; 2,878 equal; 23,499 words; 23,284 readable; 21,832 matching; 15,687 with a site. All equal the
reported values. [checks.csv](checks.csv) has all 36 comparisons. None fails under pass 2.

Expectations are exact fractions (A+B 49.7663 and so on). The upper p is an exact integer convolution of
page hypergeometrics. No Monte Carlo is involved. The dependent call, p > .05 so refuted at the gated
strength, is therefore not draw-dependent.

## Passes

* **Pass 1** is my own reading, written before any count ([plan.md](plan.md), `PASS1` in the script).
  It matched every rule item (pages, sites, disagreements, expectations, p). It differed only in coverage:
  4,035 keys and 12 unpaired against 4,024 and 1. The 11 extra keys are `fRos` P loci that exist in ZL
  only: ZL3b-n.txt:5307 5308 5420 5421 5423 5424 5425 5427 5428 5429 5430. Their page has no IT2a match, so no
  site changes.
* **Pass 2** takes the reviewed convention, read from the reader and gate code only after pass 1 was
  frozen (T442 reader `scripts/t442_ivtff.py`, `scripts/t862_gate.py`). It reproduces every number.
  The verdict is judged on pass 2.
* One pass-1 bug was fixed after seeing the first output: the locus regex stopped after one space, so
  indented lines kept leading blanks and half the words failed `[a-z]+`. I found it by comparing the readable
  count with the reported 23,284. That comparison guided the fix, so the fix is labeled exploratory. No
  convention was changed.

## Unstated steps

Single-step effect: change one step from the reviewed convention (the three that pass 1 differed on are
changed from pass 1 instead), and read the A+B row. Reported: 42 / 9,393, 58 / 9,218, expected 49.77.

| Step | Reviewed convention | Where | Alternative tried | Effect on A+B |
|---|---|---|---|---|
| Pages | Header must match `f\d+[rv]\d?`, so `fRos` is out | t442_ivtff.py:17-18 | include `fRos` (pass 1) | none on sites; keys 4,035, unpaired 12 |
| P locus type | `P` plus any suffix (P0, P1, Pb, Pc, Pr, Pt) | t862_gate.py:33 | `P` plus digit only | pages 195; plume 42 / 9,254; loop 56 / 9,064; fails |
| Drawing gaps `<->` `<~>` | split the word, like a separator | t442_ivtff.py:32 | join the halves | plume 40 / 9,198; loop 57 / 9,089; fails |
| `[a:b]` | take `a` | t442_ivtff.py:23 | `b` unreadable | plume 37 / 9,300; loop 55 / 9,116; fails |
| `{..}` | drop braces, keep contents | t442_ivtff.py:25 | keep braces (word unreadable) | plume 42 / 9,350; loop 57 / 9,147; fails |
| Apostrophe | stays in the word, so the word is unreadable | t442_ivtff.py:19 | delete it | plume 54 / 9,408; loop 58 / 9,226; fails |
| Order of markup removal | `[a:b]` first, then `<!..>` and `<@..>` | t442_ivtff.py:23-24 | comments first (pass 1) | none |
| Inline `@NNN;` codes | one unit, word unreadable | t442_ivtff.py:19 | none tried | none |
| `?` | token counted, word unreadable | t862_gate.py:69 | none tried | none |
| Commas | split tokens like `.`; flag when the separator run before a token starts with a comma and holds no gap | t442_ivtff.py:38-39 | any comma in the line (pass 1) | none |
| Empty tokens, inner blanks | dropped | t442_ivtff.py:37, 41 | same in pass 1 | none |
| Glyph units | `cth ckh cph cfh ch sh` then single letters | song_check.py:22 via vx.glyphs | same regex in pass 1 | none |
| Data files | `voynich_20261028/data` copies | t862_gate.py:128-129 | `dl/ivtff` | none; both pairs have identical SHA-256 |

[variants.csv](variants.csv) has the full rows for both passes.

Plan defect: the T862 plan and README name none of these steps. They send the reader to "T653's T442 reader".
A reader who follows the plan literally can still miss the counts by choosing a different gap, apostrophe,
brace, alternative or P-type rule. This is not a failing check.

## Controls

All 13 pass ([controls.csv](controls.csv)), run before any score was read:

* Hand-built toy pair (two pages, bench gallows, multi-site words, comma, gap, `[a:b]`, unreadable token,
  unequal count, non-P locus, page without `$L`): site counts, no-comma counts and expectation match
  hand values; the convolution equals brute-force enumeration over every flag placement; a strict
  tail differs from the inclusive tail on the toy, so the tail rule is detectable.
* Self-copy gives zero disagreements on the toy, on ZL3b and on IT2a.
* Reader swap, keeping ZL's page map, gives the same counts on the toy and the real files.
* On the real pages, the convolution's mean and variance equal the sums of the page hypergeometric values,
  and its mass equals the product of the binomials.

## Cases

[pass2_cases.csv](pass2_cases.csv) lists every disagreement (42 plume, 58 loop) as `ZL3b-n.txt:line` with the
word, the two glyphs and the IT2a line. It also lists the 1,145 unequal-count lines and the one unpaired
key. [pages.csv](pages.csv) has per-page counts.

## Limits

It confirms arithmetic from the stated rule. It does not check that either file is correct, how often the
families are lost altogether, or the gate and tilt controls of T862 (not rerun). The five parse steps above
decide the counts, so "follows from its stated rule" holds only with the reviewed reader's conventions.

## Replay

```sh
cd ~/w632
nice -n 10 python3 -I -B scripts/t1029_recount.py dl results/t1029
nice -n 10 python3 -I -B scripts/t1029_controls.py dl results/t1029
```

Two runs produced byte-identical files.
