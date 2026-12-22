# T865: do adjacent words alternate frequent and rare?

**Refuted, direction reversed: in all four cells delta is positive (+.037 to +.059), where natural text is negative (Bible median -.155).** Neighboring Voynich words have positively related type frequencies, more than a within-page shuffle gives and above every one of the 190 natural stretches (largest +.006) and Timm's 20 texts (largest +.029). The finding is refuted by the rule (every cell reversed); the Bible median -.155 is under -.05, so refuted was available.

Issue #469, plan `plan.md` (hash in `plan.sha256`), script `scripts/t865_alternation.py`.

## Scores

delta = adjacent-pair correlation of type-count ranks minus its mean over within-page shuffles. Drawing-gap marks `<->` and `<~>` are read as word spaces.

| cell | tokens | pairs | delta | 95% page-bootstrap interval | p_pos | call |
|---|---:|---:|---:|---|---:|---|
| ZL3b-A | 11,194 | 9,637 | +.043 | +.022 to +.065 | .0001 | reversed |
| ZL3b-B | 23,002 | 20,536 | +.051 | +.036 to +.065 | .0001 | reversed |
| IT2a-A | 11,081 | 9,524 | +.037 | +.015 to +.059 | .0004 | reversed |
| IT2a-B | 22,797 | 20,331 | +.059 | +.044 to +.075 | .0001 | reversed |

The p floor is 1/10,001. The null sd of delta is .0099 (A) and .0067 (B).

## Acceptance

| item | bar | result |
|---|---|---|
| null sd printed before gates | yes | `nullsd.csv` |
| null-mean formula check | abs z <= 3.5 | -1.11 to .57, all pass |
| plant-alternate (1,000) | >= 900 | 949 to 985 |
| plant-same (1,000) | >= 900 | 1,000 in all four |
| scramble false supported / reversed | <= 30 each | 0 / 2 to 5 |
| refuted band reachable (200) | >= 160 | 199 or 200 |
| swap exact | exact | pass |
| python -I random hash seed byte-identical | identical | gate cell IT2a-A, controls part 0 |
| natural stretches called supported (190) | >= 152 | 182 (median delta -.155; A -.136, B -.164) |
| shuffled false supported / reversed (1,900) | <= 57 each | 0 / 5 |
| plant on shuffled stretch found (1,000) | >= 900 | 960 |

The eight natural stretches not called supported are Finnish (7 of 10) and German (1 of 10). Finnish deltas run -.109 to +.006, still below every Voynich cell.

## Beside, no verdict

| variant | ZL3b-A | ZL3b-B | IT2a-A | IT2a-B |
|---|---:|---:|---:|---:|
| rank taken inside each glyph-length class | +.062 | +.055 | +.055 | +.062 |
| first and second word of each line only | +.021 | +.013 | +.014 | +.019 |

- Length does not explain it: ranking inside length classes leaves delta positive in every cell, a little larger.
- The line opening is not the source: the first-second pairs sit near +.01 to +.02 with intervals reaching -.03 to +.07, so the positive link is in the line's middle.
- Timm's 20 texts range -.009 to +.029 (median +.011), 6 of 20 called reversed at 400-word pseudo-pages. The Naibbe ciphertext is -.014, the only text near the natural side, and still above the supported bar.

## What this does and does not say

- The positive delta is not page drift (the null shuffles words inside each page) and not word length (checked above). It is clustering of frequent words with frequent words and rare with rare, at the neighbor level.
- It does not say why. Local reuse (F048, F288: near relatives and copying from the last lines) is a candidate that this test does not separate, and so is the junction (F923).
- Pseudo-pages for the natural texts are 400 words, a different unit from folios; the natural effect (-.13 to -.16, shuffle sd .007 to .010) is far outside that difference.

## Deviations

1. After the null sd print the refuted bound moved from the lower bound above -.02 to above -.05, since a scramble would clear -.02 in only about 52% (A) of copies; accepted by the coordinator before any gate.
2. The tokenizer reads `<->` and `<~>` as spaces (769 gap marks in the IT2a P-lines and 742 in ZL3b), unlike T848's parser.

## Files

`reader.csv`, `nullsd.csv`, `gates_*.csv`, `gates.csv`, `controls_part*.csv`, `controls_stretches.csv`, `controls.csv`, `determinism.csv`, `scores.csv`, `beside.csv`, `alternation.svg`, `logs/`.
