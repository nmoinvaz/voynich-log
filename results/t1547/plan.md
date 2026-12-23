# T1547 plan: independent recount of T103's stream rho

Written before any count. Script: `scripts/t1547_recount.py` (standard library only, own code).

## Independence breach (disclosed)

While reading forbidden-script docstrings, the awk one-liner given in the task did not stop for
`t066_stream.py`, because that file's docstring opens and closes on line 1 (the `NR>1` exit never
fires). The whole file (about 30 lines) was printed. It showed: the cell filter (expected
across-space pairs >= 20), the obs/exp formulas, lines of 8 words for languages, `bible(n)[:30000]`
and a Spearman helper imported from another script. These conventions were seen before this plan
was written. Everything below that matches them is therefore not independent. I flag each such
step in the unstated-steps table. `t101_104.py`, `t071_stream_cut.py`, `t095_100_battery.py` and
`t042_syllables.py` were read only through `ast.get_docstring` (the docstrings say nothing about
conventions). `t101_104.py` itself was not opened.

## Hypothesis

T103's values follow from its stated rule when recomputed by an independent runner.

| Text | Target rho | Target cells |
|---|---:|---:|
| Latin words | +0.09 | 193 |
| Latin syllables (T042 syllabifier) | +0.14 | 252 |
| Latin re-cut at random | +0.99 | 266 |
| Latin 4-letter blocks | +0.99 | 289 |
| Voynich A (T097) | +0.46 | not stated |
| Voynich B (T097) | +0.62 | not stated |

Calls to check: re-cut Latin >= +0.40 (gate, T103 row), so "rho does not point to melody";
F100 says real words and syllables sit low (+0.09, +0.14) and the Voynich sits between.

Favors: all deciding values match under the tolerances below and the calls follow.
Refutes: any deciding value fails, with the case as file:line in checks.csv.
Undecided: a check cannot run.

## Rule as rebuilt from the reports and the task rows (T103, T097, T071, T042, F100)

1. Units are words (or syllables, blocks), grouped in lines. Across pairs: (last glyph of unit i,
   first glyph of unit i+1) inside one line. Within pairs: adjacent glyphs inside one unit.
2. Across expected e(x,y) = A_end(x) * A_start(y) / N_across. Within expected
   w(x,y) = W_first(x) * W_second(y) / N_within (marginals of the within-word pairs).
3. Cells: pairs (x,y) observed across with e >= 20 (T097 row) and x, y both seen within words.
4. rho = Spearman (average ranks for ties) of across obs/e against within obs/w over cells.
5. Languages: first 30,000 words (T097 table: Units 30,000), cut into lines of 8 units (T104 row:
   Latin 8-word cuts, 3,750 lines = 30,000/8).
6. Latin words: verse text of `dl/bible/Latin.xml`, lower-cased, non-letters dropped.

## Primary conventions, fixed here (everything else is an alternate)

| Step | Primary | Alternates run and shown |
|---|---|---|
| Random re-cut | letters of the 30,000 words joined; the word-length sequence is randomly permuted and the stream cut by it; lines of 8 | Bernoulli boundary with p = words/letters |
| 4-letter blocks | letters of the 30,000 words joined, cut in 4s (last short block dropped), lines of 8 | first 30,000 blocks |
| Syllabifier | nucleus = maximal vowel run (aeiouy, any case folded, `qu` and word-initial `i`+vowel are not special-cased); one consonant between nuclei goes right; a cluster gives the right side the longest valid onset (stop+liquid, s+stop, s+stop+liquid, single consonant) and the rest stays left; checked on `prin-ci-pio crea-vit ter-ram spi-ri-tus` (T042 row) | S2: cluster split in the middle (`ves-ti`, `an-gu-lus` style: all but the last consonant stay left); S3: max onset only, no stop+liquid exception. Units: syllables of the first 30,000 words; alternate: first 30,000 syllables |
| Voynich source | `dl/ivtff/ZL3b-n.txt`, locus lines, language by page `$L` (A or B), `$L=` other pages dropped | none |
| Voynich words | break on `.`, `,`, `<->`, `<~>`; remove `<...>` markup, `@NNN;` codes; `{...}` deleted with its letters (logged-loader reading); `[a:b]` takes `a`; words with `?` kept as they are; glyph units `cth ckh cph cfh ch sh` are single glyphs | committed loader: braces keep letters (`{ck}` -> `ck`) |
| Voynich lines | one locus line = one line; across pairs stay inside it | none |
| Voynich calibration | token counts must reproduce T097 (A 11,232; B 23,039) | variants listed in README when the primary misses |

## Tolerances (set before counting)

| Quantity | Match rule |
|---|---|
| Token counts, line counts, cells for Latin words, syllables, blocks, Voynich | exact (deterministic given the unstated conventions above) |
| rho, deterministic cases | equal to the printed 2 decimals, i.e. `abs(own - target) <= 0.005` |
| Random re-cut rho and cells | 40 draws (seeds 0..39). Target had one draw of unknown count, so SE_target is taken equal to the SD of my draws. Match if `abs(mean - target) <= 4*sqrt(SD^2 + SD^2/40) + half the last printed digit` (0.005 for rho, 0.5 for cells). Where SD is 0 or p is at 0/1 the pooled-p rule from the task applies |
| Hash seeds | pipeline is run under PYTHONHASHSEED 0..4 and must agree (all keys are sorted before use) |
| Gate | re-cut rho >= +0.40 judged by the same draw rule (every one of the 40 draws is also reported) |

## Deciding rows

Deciding: rho and cell count for Latin words, syllables, re-cut, 4-letter blocks; rho for Voynich A
and B (with their token counts as precondition); the gate outcome (re-cut >= +0.40) and the call
"rho is not a sign of melody".

Not deciding (reported only): Voynich cell counts (target states none), alternates, the committed
loader's values.

## Order of work

1. Write `scripts/t1547_recount.py` and run it twice (byte-identical output), then over hash seeds.
2. Save outputs and their sha256 in `results/t1547/counts.sha256`.
3. Only then read `t101_104.py` / `t042_syllables.py` / `vx.py` loader to fill the unstated-steps table
   and judge the numbers under the reviewed code's conventions where they differ.
