# T640 plan: does copying from the lines above give the line traits no cipher scribe has?

Written before any T640 number was computed. Issue #249. Texts are generated or stored; the Voynich values and bands are T606's.

## Hypothesis (the scribe's process)

A 15th-century scribe who fills a page by altering words he sees above him on it (the line above, the same
column) would also tie his line openings together and echo the first glyph of the word above. T606's cipher scribes
(T595's A and B) write each line from tables with no look at the page and sit at chance on those ties (2 of 27
unfitted rows met). Timm's copying generator already shows the echo (F455). If copying explains the line traits,
a copying generator meets the line traits that the cipher misses.

Strongest alternative: the line traits are habits at the line start (a lead-in stroke, a preferred first glyph), not
copying. Then a copying generator meets them only where its code writes the line start in by hand. The audit below
separates the two before scoring.

## Texts

| Text | Source | Size | Samples |
|---|---|---|---|
| Timm | `voynich_phase6/data/timm_generated_text.txt`, loader `timm_lines` (as `scripts/t434t_timm_own_lines.py`), 29-line pages | 10,902 words, 1,200 lines | see below |
| T289 | `fabriquer` of `scripts/t289_fuse.py` with T303's settings (`BEST`, v .8, L 60, J 0, class `Scribe` of `t295_common`), seeds 21-25; A at seed, B at seed + 100, as T303 | A and B word counts | 5 per section |
| T595 pair | `results/t595/{A,B}_seed980..984` | control only | 5 |

Voynich ZL3b, T606's code path: A 11,194 words, B 23,034 words (counted in T595's matched texts).

**Timm yields no sample of A's or B's size.** The stored text has 10,902 words, fewer than A's 11,194. The disjoint-sample rule
gives 0 samples for A and 0 for B. A fresh Timm run (new seeds, the vendored Java in `voynich_phase24`) would give more, but
F455 notes that running the downloaded code needs approval. It is not run here. Fallback, fixed now:

- One sample, the whole text, 97.4% of A's size and 47.3% of B's.
- Scored against A's values and bands (A arm) and against B's (B arm). The two arms are one text, so they are not independent.
- The verdict uses raw values. Opening MI z grows with sample size, so for B the z is also shown scaled by
  sqrt(23,034 / 10,902) (exploratory, not in the verdict).
- With one sample the median is the value, and there is no seed range.

Timm's paragraphs: a page ends a paragraph; so does a line shorter than 53 characters (T434t's rule; the generator gives a
paragraph's last line a random shorter limit). Lines are the stored lines. A paragraph's lines are the adjacent pairs T549 scores.

T289's layout: one entry per Voynich page of the section in file order (`zl_lines`, aligned with T554's page list), one
line per Voynich paragraph line, with the line's word count; paragraph breaks come from the Voynich paragraph-start marks.
The reserve is the 147 commonest words of the section (T289's `BEST["reserve"]`), so the generator sees the section's own
common words and its own line lengths. Settings stay those fitted on B (T303 used them for A too).

## Audit: every rule that refers to line position, the line above or a paragraph start

Read in the vendored Java source (`voynich_phase24/vendor/timm/source`, `conf.properties` and the code) and in `fabriquer`.
Class: **copy** = the mechanism under test (looking at a line above); **built in** = code that sets what a line, paragraph or
page starts or ends with, whatever the line above holds.

### Timm (config in the text header: curveline, page chooser, slim morph, final substitutions on)

| Rule | Where | Class |
|---|---|---|
| source word taken from a random earlier line of the same page | `PageSourceGroupChooser.chooseFromPage` | copy |
| the same character position as the word being written with chance 28% (14% for a line's first word, which then takes the source line's first word) | `same_position_probability`, `chooseFromPage`, `calcLinePosition` | copy (the echo) |
| paragraph-initial line: sources from earlier paragraph-initial lines, 70% per word | `chooseFromParagraphInitialLines`, `PARAGRAPH_INITIAL_PROBABILITY` | built in (paragraph start) |
| line start: with chance 30% a lead-in glyph is prefixed, o 45%, y 30%, d 15%, s 10% (only when the word has none) | `AbstractBaseGroupMorpher.handleGallows` and `addLineInitalGlyph`, `Glyph.randomLineInitalGlyph` | **built in (y, sh, ch, line-start glyph mix)** |
| mid-line: a leading o, y, d or s is removed with a small chance | `handleGallows`, `removeLineInitalGlyph` | built in |
| paragraph-initial first word: gallow added; first-line gallow set k, t, p, f; later lines use k, t only | `addGallow`, `replaceWithFirstLineGallows`, `replaceFirstLineGallows` | built in (paragraph start; t) |
| a word that does not fit takes a line-final form (ol, or, al, ar to om; iin to im; ...) or a shorter spelling | `tryToTrim`, `Glyph.finalLineReplacements` | built in (line end, not one of the 7) |
| line length 55 characters; a paragraph's last line a random shorter length (15 minimum); 29 lines a page; a paragraph break after 4 lines or more with chance 10% per line | `text.max_line_length`, `min_line_length`, `lines_per_page`, `generateText` | layout |
| the first line of a page is always paragraph-initial | `generateText` | layout |

### T289 (`fabriquer`, `BEST`)

| Rule | Where | Class |
|---|---|---|
| word taken from the line above at the same index (+-1), chance `haut` .013 | `fabriquer` | copy |
| word taken from earlier on the page, mean 60 words back, `page` .33; a run continues, `suite` .32 | `fabriquer` | copy (not line-aware) |
| a word taken from the left in the same line, `gauche` .059 | `fabriquer` | copy |
| line's first word: with chance `marque_debut` .98 a letter of d s y p t o q k, chosen uniformly, is prefixed or replaces the first glyph | `INITIALES` | **built in (y, t, sh, ch, line-start glyph mix)** |
| line's last word: with chance `marque_fin` .35 a line-final form (y to am, in/r/l to m, "" to g) | `FINALES` | built in (line end, not one of the 7) |
| agreement with the previous word (`accord` .63) is skipped for a line's first word | `fabriquer` | built in (no junction across the break) |
| line and page lengths, paragraph starts, the 147-word reserve | Voynich layout | layout |

### Traits written in, per generator (fixed now)

| Trait | Timm | T289 |
|---|---|---|
| echo peak | copy | copy |
| same-opening O/E | copy | copy |
| opening MI z | copy | copy |
| y-words opening a line | **built in** | **built in** |
| sh lead-in | **built in** (s lead-in) | **built in** |
| t line-start share | not built in (gallow rule only mid-paragraph) | **built in** |
| ch line-start share | **built in** (lead-in glyph displaces ch) | **built in** |

## Traits

The seven line traits, through T606's scorers imported unchanged (T549 `view`, `echo`, `openings`; T583 `lead`; T379 `measure`
through T606's `shlead`) and T632's `expected` and `moments` for t and ch:

| Trait | Band | Null |
|---|---|---|
| echo peak | .028 to .088 | 0 |
| same-opening O/E | Voynich +-.10 | 1 |
| opening MI z | Voynich +-25%, same side of 0 | 0 |
| y-words opening a line | +-25%, above the text's own share of all words that open a line | that share |
| sh lead-in difference | +-25%, same side of 0 | 0 |
| t line-start share (T632, "All") | +-25%, above the text's expected share (T632's exact within-line mean) | that share |
| ch line-start share (T632, "All") | +-25%, below the text's expected share | that share |

T606 set no band for t and ch. They get its 25% convention with the Voynich value from T632 (ZL3b, "All" rows: A t 38.6%, ch 3.7%; B t 41.0%, ch 1.8%).
T606's `band`, `judge` logic is reused for the others. A median in the band on the wrong side of the null is a miss.

Beside the verdict, not counted: same word twice O/E; partner excess (T289's texts only, T554 `sheet_stats`, which needs the
Voynich's page list; Timm has no pages to match); split share at 1,000, 4,000 and 8,000 words (T592, random page draws).

## Rule

- Met: the median over the samples lies in the band (T606's `judge`; Timm has one sample, so no seed range).
- **Favored**: one generator meets at least 4 of the 7 line traits in both sections.
- **Refuted**: both generators meet at most 2 of the 7 in both sections.
- **Partial**: otherwise.
- Without the built-in traits: for a generator with k traits not built in, favored needs at least ceil(4k/7) met in both sections
  (T289: k = 3, so 2; Timm: k = 4, so 3), refuted needs both generators at most floor(2k/7) in both sections
  (k = 3: 0; k = 4: 1). The report gives both verdicts. A "favored" that appears only with the built-in traits counted says
  the generator writes the traits, not that copying explains them.

## Controls, run first, output kept even if failed

1. T606's Voynich column reproduced through T606's own `voynich()` (all 29 rows equal `results/t606/t606.json`), plus T632's
   ZL3b y, t and ch shares (A 231/704, 132/342, 79/2143; B 355/972, 244/595, 60/3370).
2. T595's stored pair (A and B, seeds 980-984) through the same scorers: each T606 model median equal to `t606.json`.
3. Each generator's lines shuffled within page (T289 per sample; Timm once, three shuffles): echo peak below .028 and opening MI z below 2.
4. T289: seed 21 of the A and B layouts reproduces `T303`'s `Scribe` stream for B when given the B layout (word-for-word, first page).

If a control fails, the report says so and no generator is scored for the verdict.

## Abstaining

A trait with no value (T379's minimum of 30 words) is untestable for that cell and counts as not met; the cell is listed.
Seeds are not replaced. Anything chosen after seeing results is labeled exploratory.

## Can the evidence go both ways?

Yes. Each trait can fall in or out of its band on both generators; the shuffle control shows the scorers can return zero.
Timm's single sample and the 25% bands are narrow against sampling noise; a miss there says less than a miss on the banded echo and openings.

## Addendum before scoring: the missing loader

`research/2026-12-19-fabrication/batterie.py` imports `commun` (`lire_ivtff`) from a folder that is not in this checkout, so T289's
generator cannot run as it stands. `scripts/t640_line_copy.py` supplies a stand-in `lire_ivtff` (paragraph loci, `[a:b]` as `a`, `{x}` as `x`,
uncertain spaces as spaces: the reading `zl_lines` uses). A grid of 16 variants against the Voynich B row of `results/t289.md`
(page style 5.71, share > 2 96%, medians 7.0 / 5.8 / 5.7 / 3.9, rise +.25) matched none exactly; the chosen variant gives 5.69, 98%,
6.8 / 5.9 / 5.4 / 3.9, +.26. The variant was chosen for using the project's own word reading, before any generated text was scored.
The T289 texts here are therefore regenerations with a near, not identical, layout and reserve, and T303's stored numbers are not reproduced.
The report states this caveat on every T289 row.

## Correction before scoring (word count)

The loader `timm_lines` keeps alphabetic tokens only, so Timm's text is 10,832 words (the raw count of 10,902 includes non-alphabetic
tokens), 96.8% of A's 11,194 and 47.0% of B's 23,034. The rule is unchanged: 0 disjoint samples of either size, one whole-text sample as fallback.
