# T1790 plan: does Timm's self-citation text keep its words to its pages?

Issue #1396. A new test, not a recount. Measure only, no decoding.

No Timm or Naibbe share is computed yet. Seen before this plan: T1785's results (`results/t1785/`), T1789's results, Timm's file header, its line count (1,200) and word count (10,832).

## Question

T1785 found page topic a far larger part of the neighbor-word link in the Voynich than in herbal and recipe texts. Timm's generator copies earlier words with small changes and carries no plaintext. Is its page-topic share as large as the Voynich's?

## Statistic

As T1785 at fa61076e, by importing its code:

* Topic share = 1 - beyond / link, from `measure()` of `scripts/t1776_explore_page.py`, run through `base()` of `scripts/t1785.py` (20 shuffles).
* Pairs are neighbors within a line. `link` is their mutual information minus its mean over whole-text shuffles of the right words. `beyond` subtracts the mean over shuffles within each page.
* Seeds 1785 to 1789. Pages, loaders and `cell()` are T1783's.

## Texts

| text | source | unit and line | words |
|---|---|---|---|
| IT2a A, B | as T1785 | as T1785 | first 11,000 a section |
| Timm | `dl/timm_gen/repo/executable/generate/generated_text.txt`, SHA-256 `1e954a17b157e83f04ea21353ba877f70084b828b812fab3944347ac2888dc11` | each text line is one unit of one line | all 10,832 |
| Naibbe (beside) | archive `voynich_20261028/controls/generated/naibbe_ciphertext.txt`, SHA-256 `0a513353388ab77af3650c2e9906bc8d5d9563f90bee3fa34ebc7f4089891f60` | each text line is one unit of one line | first 11,000 |

Timm: lines starting with `#` and empty lines are dropped. A line splits at spaces. Every word is kept; the loader stops unless all are runs of a-z. The header's two token counts add to 10,834. Its initial line has 11 words and the text's first line has 9, which likely explains the difference.

Naibbe: read as T1789 read it. Lines starting with `#` are skipped, a line splits at spaces, periods and commas, and a word with a character outside a-z is dropped.

The statistic uses only whether two words are the same, so letters and EVA glyphs give the same value.

## Pages

* Deciding: whole consecutive lines grouped by T1783's `group()` to IT2a's mean words per page, 96.49 (A) and 211.54 (B).
* These pages cut across the generator's own 29-line pages. Those are reported beside.

## Gate and power forecast, before any Timm or Naibbe share

1. **T1785's controls.** `scripts/t1785.py gate` prints exactly `results/t1785/gate.md`, byte for byte. That file holds the positive control (the plant raises the Latin Bible's share by at least .04 in all 10 runs), the negative control (Latin Bible lines dealt to pages at random: |share| at most .05 in all 10 runs) and the controls' pair counts (at least 3,000). Its last line is `gate: pass`.
2. **IT2a.** The IT2a A and B rows, recomputed, equal `results/t1785/score.json` in every field, with no rounding.
3. **Timm pairs.** At least 3,000 neighbor pairs at both page sizes.

Any failure: **control-failed**, and Timm is not scored.

**Forecast.** IT2a's seed shares run from .307 to .373 (A) and .185 to .233 (B), with medians .3521 and .2086. Timm is supported below .3221 (A) and .1786 (B), and refuted at or above .3521 and .2086. The negative control puts the floor near .03 or lower, so both outcomes can be reached. The seed ranges are wider than the .03 margin, so a Timm share close to IT2a's is not resolved.

## Decision rule

The issue says "Timm's median share is below IT2a's by more than .03". The reading fixed here: the median of the five seed shares, for Timm and for IT2a alike. T1785 used the mean, so the verdict under means is reported beside. The median decides. Unrounded values are compared.

* **Supported:** IT2a's median minus Timm's is more than .03 at both page sizes.
* **Refuted:** Timm's median is at or above IT2a's at both page sizes.
* **Undecided:** otherwise. Also if any deciding share is undefined (`link` of 0 or less in any seed).

## Not deciding

* Timm on its own pages of 29 lines (the last has 11).
* The link and the page-topic part (link minus beyond) in bits.
* Timm's lines dealt to the grouped pages at random (`random.Random(s + 2000)`), Timm's own floor. This is added here; the issue does not ask for it.
* Naibbe on grouped pages.
* T1785's herbal and recipe shares, quoted from its file.

## Code pin

T1785's run script checks `git diff --quiet ceaec744` over `scripts/t1776_explore*.py` and others. It now exits 1 on `origin/main`: four exploratory files added later match the glob. No file it pinned was modified or deleted, and none of the four is imported. `scripts/t1790_run.sh` runs the same check with `--diff-filter=a`, which leaves out added files. It also checks `scripts/t1785.py` and `results/t1785` against fa61076e. This was reported to the coordinator before any run.

`scripts/data_graphs.py` is imported as it is.

## Commands

    scripts/t1790_run.sh gate
    scripts/t1790_run.sh score

Each runs its step twice with `python3.14 -I -B` at `nice -n 10` and compares the outputs byte for byte. No value depends on set order, and `-I` gives each run its own random hash seed.
