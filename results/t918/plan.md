## T918 plan: do Voynich words keep their own clumping habit from page to page?

Issue #521. Written before the gate ran and before any statistic of the real page order.

### Hypothesis

A Voynich word type keeps its own clumping habit from page to page. A type that clusters on one half of
the pages clusters on the other, as in real text and unlike a word that stands for one or two plaintext
letters.

### Data

- ZL3b-n and IT2a-n, P loci. Drawing gaps and doubtful spaces read as word spaces, the first reading of
  `[a:b]`, words outside a-z dropped. The rosettes page fRos is a page where the file has P loci on it
  (ZL only).
- Currier B decides. Pages are grouped by illustration type and hand (`$I`, `$H`). Within a group, pages
  alternate in file order between two halves.
- Types with 3 or more tokens in each half. Counts are in `reader.csv`.

### Statistic

- Per half, D = pages holding the type / pages expected if its tokens in each group fell at random among
  that group's token slots (exact), summed over groups.
- Weighted ridge regression per half, weights sqrt(smaller of the type's two half counts). Columns:
  intercept, log n, log² n, 1/n (unpenalized); glyph length, a count per glyph seen 10 or more times
  across the types, and counts of the 40 commonest glyph pairs, word edges included (penalty 1). `ch` and
  `sh` are one glyph each.
- r = weighted correlation of the two halves' residuals.

### Null

2,000 shuffles of words among the pages of each group, the whole pipeline rerun. p = share of draws with
r at or above the observed one. Every gate copy keeps each group's words, so one null serves them all.

### Verdict (B)

| verdict | rule |
|---|---|
| control-failed | a gate row fails |
| supported | r ≥ .16 and p ≤ .0025 in both readings |
| refuted | r ≤ .08 in both readings |
| undecided | otherwise |

### Gate

200 copies each, in each reading. A copy is supported if r ≥ .16 and p ≤ .0025, refuted if r ≤ .08.

| plant | copy | bar |
|---|---|---|
| shuffled | words shuffled among pages within group | supported ≤ 4, refuted ≥ 160 |
| content | 30% of types with 6+ tokens get their own pages in each group (gamma shape 1) | supported ≥ 170 |
| style_named | pages favor 14 spelling families the regression mostly sees | supported ≤ 10 |
| style_named_drift | the same, the preference drifting over pages (AR .9) | supported ≤ 10 |
| style_unnamed | pages favor 10 families it does not name | supported ≤ 10 |
| style_unnamed_drift | the same, drifting | supported ≤ 10 |

The families are listed in the script. Each style plant's strength is the first sd from .60 in steps of
.05 at which the median family varies between pages at least 5.8 times as much as shuffled words, measured
within groups (`stylevar.csv`). 5.8 is B's figure across all its pages (F254), above what T253 found within
hand and section (3.3, both languages).

### Beside, no verdict

Currier A with its own null; halves by alternate quires; 38 Bible stretches, 20 Timm texts and 9 Naibbe
stretches poured into B's pages and groups; the 10 most and least clumped types.

### Reading

Supported would not tell language from self-citation (Timm passes); it counts against a Naibbe-style
letter cipher. Refuted counts against word-for-word plaintext and against Timm.

### Pilot

`scripts/t918_pilot.py` gives the figures in the issue. Its two page-style rows dealt words by the unnamed
families only, at sd .6: the second dealing replaced the first. The gate here runs named and unnamed
families as separate plants.

### Run

    A="DL REPO results/t918"
    nice -n 10 uv run --no-project --with numpy python scripts/t918_run.py $A reader
    # then stylevar, gate, score, beside

DL holds `ivtff/` and `bible-corpus/`; REPO holds the Naibbe ciphertext.
