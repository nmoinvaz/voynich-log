# T1419 plan: recount of T066

Written before any count. Sources read: results/t066.md, T066's row in tasks.csv, F062, issue #1022.

## What is counted

For Currier A and Currier B in ZL3b, the Spearman rho between across-space observed/expected and
within-word observed/expected of the same glyph pair, over cells with 20 or more expected
across-space pairs. Also the number of cells.

## Parse steps

1. dl/ivtff/ZL3b-n.txt. A page's language is `$L` in its header. Pages without `$L` are left out.
2. Every locus line of an A or B page is read, of any locus type. Lines are not joined.
3. Remove `<!...>`, `<%>` and `<$>`. `<->` and `<~>` separate words.
4. `[a:b]` takes the first reading. An `@nnn;` code is one glyph.
5. Braces: two readings, contents kept and `{...}` deleted. An apostrophe is dropped.
6. Words are split at `.`, `,` and blank. A word holding `?` or `*` is dropped, and no
   across-space pair is formed with it or over it.
7. Glyph units: cth, ckh, cph, cfh, ch, sh are one glyph each (longest first); every other
   character is one glyph. The report and row name no unit, so single EVA characters are also counted.

## Statistic

- Across pair (x, y): last glyph of a word, first glyph of the next word on the same line.
  Expected = n(x as last) * n(y as first) / number of across pairs.
- Within pair (x, y): adjacent glyphs in a word. Expected = n(x as first of a within pair) *
  n(y as second) / number of within pairs.
- Kept cells: across expected >= 20. A cell with within expected 0 is left out of the rho.
- Rho: Pearson correlation of average ranks of the two observed/expected ratios.

## Tolerances

No value rests on random draws, so every tolerance is exact.

| Value | Target | Tolerance | Decides |
|---|---:|---|---|
| A cells | 73 | exact integer | yes |
| B cells | 72 | exact integer | yes |
| A rho | +0.46 | prints the same at 2 decimals | yes |
| B rho | +0.62 | prints the same at 2 decimals | yes |
| A rho >= 0.09 + 0.2 | True | exact | yes |
| B rho >= 0.09 + 0.2 | True | exact | yes |
| Timm cells | 65 | exact integer | no |
| Timm rho | +0.12 | prints the same at 2 decimals | no |

The five languages' rows are taken as printed. The row names no Timm file, so the Timm row is
counted after the reviewed code is read, and is not blind.

## Decision rule

Supported if every deciding value matches and both calls follow. Refuted if a deciding value fails
under the reviewed code's convention, with the concrete case. Undecided if a check cannot run.
Where the logged values reproduce only with `{...}` deleted, they are judged under that loader and
the kept-braces values are reported beside them.
