# T1783 plan: page-topic share against herbal and recipe texts

Issue #1389. Written before any value it judges. Measure only, no decoding.

## Question

Is page topic a larger part of the link between neighboring words in Voynich pages than in texts where a page treats one plant or one dish?

## Statistic

`measure()` of `scripts/t1776_explore_page.py` as at 222eaef9, run as that code: the script is read up to its first run and executed, not copied or edited.

* Pairs: neighbors within a line, same-word pairs kept.
* `link` = mutual information minus its mean over 5 whole-text shuffles of the right words.
* `beyond` = mutual information minus its mean over 5 shuffles of the right words within each page.
* Topic share = 1 - beyond / link.
* Seeds 1783 to 1787, each a fresh `random.Random(seed)`. A text's share is the mean of the five shares. Each seed's verdict is shown too but does not decide.

## Texts

All are cut to the first 11,000 words, or all they have. Words are unmerged.

| text | source | unit | line | word splitter |
|---|---|---|---|---|
| IT2a A, B | `dl/ivtff/IT2a-n.txt`, SHA-256 checked | folio side | transcription line | `t328_gap_junction.lines`: paragraph loci, words of EVA letters only, as glyphs |
| ZL3b A, B | `dl/ivtff/ZL3b-n.txt`, SHA-256 checked | folio side | transcription line | same |
| Macer | archive `research/2026-11-18-opcheor-paralleles/latin/vers.tsv` (816e49d) | one `notice` | one verse | marks dropped, casefold, j to i, v to u, runs of a-z |
| Dioscorides | `dl/dioscorides/dioscorides.xml` | innermost div holding a text | 9 words, within a unit | marks dropped, casefold, runs of letters |
| Apicius | `dl/apicius/apicius1..5.shtml` | one recipe | 9 words, within a unit | as Macer |

Lines do not cross units, so no pair crosses a unit.

**Macer.** Every notice with a word is kept, in file order. `scripts/t081_first_line_macer.py` does not drop marks; dropping them keeps `Aloë` one word.

**Dioscorides.** A div's text is what it holds outside its child divs. Each chapter or section div with such text is one unit, so a chapter split into sections gives several. Left out: the text of book and edition divs (headings), every div with `n="preface"`, and `note`, `head` and `del` elements (apparatus and words the editor deletes). `add` is kept. A preface treats no one plant; keeping it would likely lower the control's share.

**Apicius.** Each file is read as UTF-8, or else cp1252, from `<body` to the first `<table` (the footer), and split at `<p>` tags. A paragraph starting `1.`, `2.` and so on opens a recipe, and the paragraphs after it belong to it. A book heading (`LIBER`, `DE RE COQUINARIA`) or chapter heading (Roman numeral) closes the recipe and is left out; unnumbered text after it is a recipe of its own. The recipe title is part of the recipe. The characters `ì î ñ` are stray bytes the pages use as quotes and dashes, read as spaces; soft hyphens are removed. Only books I to V are on disk.

## Pages

* Grouped pages (deciding): whole consecutive units. The next unit joins the page while that brings the page's size no further from the target. The target is the mean words per page of IT2a A (controls "as A") or B ("as B"), over the first 11,000 words.
* A unit larger than the target is a page by itself, or takes small neighbors with it, so a control's pages can exceed the target. Macer's notices are larger than A's pages. Real words per page is reported.
* Natural pages (not deciding): one unit a page.

## Gate and power forecast, before any IT2a share

Only IT2a's word and page counts are read here, for the page targets.

1. **Pairs.** Each control has at least 3,000 neighbor pairs.
2. **Positive control.** The Latin Bible as the script's `lang()` pages it (as A and as B). For each seed s, `random.Random(s + 1000)` picks on each page `round(.2 x types)` word types and changes one letter of each, at a random position, to another letter of the text. All tokens of the type on that page change alike. Bar: planted share minus raw share is at least .10 in all 5 seeds, both page sizes.
3. **Negative control.** The same Bible pages with all lines dealt to pages at random (`random.Random(s + 2000)`), keeping each page's line count. There is no page topic left. Bar: |share| at most .05 in all 5 seeds, both page sizes.

Any failure: **control-failed**, and the manuscript is not scored.

The issue's gate names items 1 and 2. Item 3 is added here, as the task message asks for a negative control with a bar.

## Decision rule

For A and for B, IT2a's share is compared with the three controls paged to that section's size.

* **Supported:** IT2a's share in A and in B is each above every control's by more than .03.
* **Refuted:** IT2a's share in A or in B is at or below the highest control's.
* **Undecided:** otherwise. Also if any deciding share is undefined (`link` of 0 or less in any seed).

Unrounded values are compared.

## Not deciding

ZL3b (seen before the rule), the T1776 full merge (`cut(w, 9, 9)`), natural pages, and single seeds.

## Known limits

* Each text is one sample. No sampling error enters the rule.
* The within-page shuffle can put a word back beside its own neighbor, so small pages have a small floor on the share. The negative control shows its size.
* The controls are one text each in Latin verse, Greek prose and Latin prose.

## Commands

    scripts/t1783_run.sh gate
    scripts/t1783_run.sh score

Each runs its step twice with `python3.14 -I -B` at `nice -n 10` and compares the outputs byte for byte. No value depends on set order, and `-I` gives each run its own random hash seed.
