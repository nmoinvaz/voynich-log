# T1435 (#1038): independent recount of T104's Voynich line-edge distinctiveness

Frozen before any count. Written from issue #1038, the T104 section of
`results/t101_104.md`, the T104 task row, F101, and the parent task rows T098,
T101 and T118. `scripts/t101_104.py` and its imports are unopened.

## Deciding rows

Each must match to its last printed digit. None is expected to need draws.

| id | value | printed | passes when own value |
|---|---|---:|---|
| D1 | Voynich A lines | 1,514 | equals 1514 |
| D2 | Voynich B lines | 2,439 | equals 2439 |
| D3 | A first-symbol share | 2.5% | formats to 2.5 (in [2.45, 2.55)) |
| D4 | A last-symbol share | 2.1% | in [2.05, 2.15) |
| D5 | B first-symbol share | 3.9% | in [3.85, 3.95) |
| D6 | B last-symbol share | 2.6% | in [2.55, 2.65) |
| D7 | Voynich over chant word phrases | "3-8x" | smallest and largest of own A, B share over printed 0.5 (first) and 0.8 (last) round to 3 and 8 |
| D8 | call | F101 | with own A shares and printed chant values: chant words fall between a quarter and half of the bars (not phrase-like, not refuted), neume phrases are below a quarter on both |

D7 reads "chant phrase values" as the chant word phrases. With the neume rows
the top ratio is far above 8. F101's verdict field is "undecided", which D8 tests.

Out of scope, taken as printed: chant, neume, staff-line, Latin and Timm rows.

## Draws

If the reviewed code turns out to subtract or divide by a within-page shuffle
mean, D3 to D6 are draw-based instead. A value then matches if
|own - printed| <= 4 sqrt(SE_target^2 + SE_own^2) + 0.05 points, with
SE_target = SE_own sqrt(own draws / target draws) and the target's draw count
as its code ran it.

## Verdict

supported if D1 to D8 all match. refuted if one fails under the judged reading,
with a concrete case. undecided if a check cannot run.

## Blind reading (first pass, before reading the code)

- ZL3b-n from `dl/ivtff`. Language from the page header `$L`; every page with A or B.
- Paragraph loci (type P) only. One locus is one line.
- `<!...>` comments removed. `<->` and `<~>` split words; so do `.` and `,`.
- `[a:b]` takes the first reading. `{...}` letters are kept. `@NNN;`, `?` and any
  other non a-z word is dropped before positions are assigned.
- Glyph units: cth, ckh, cph, cfh, ch, sh, else one letter.
- Lines with fewer than 2 kept words are dropped.
- Position: first word, last word, every other word "middle".
- Share = I(position; symbol) / H(symbol), plug-in entropies, no correction,
  pooled over all words of one language. First-symbol share uses each word's
  first glyph, last-symbol share its last glyph.

Each choice above gets a one-step variant, and the variant's effect is reported.
Where the reviewed code differs on a step the report and task row leave open,
the code's convention is judged, and listed in the unstated-steps table as
fitted rather than independent. If the printed values need the loader as it ran
on 2026-12-18 (for example `{...}` letters deleted), that loader is judged and
the committed loader's values are reported beside it.

## Order

1. Push this plan.
2. Push the blind pass.
3. Read the reviewed code, adopt its open conventions, rerun.
4. Two runs byte-identical; negative control in the compare script.

Python 3.10 standard library, one process, below-normal priority. Solver at
73d38a1c (built, unused). No subagents, no decoding.
