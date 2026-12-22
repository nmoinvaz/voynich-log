# T777 plan: are word endings chosen with the next word in view?

Committed with the gate. No ending of a first-line pair has been counted or compared.

## Change to the filed rule

Filed, forward only was P(ending | rest of the word). That leaves out the junction: the next word's first glyph predicts the ending whichever way the link runs. The filed s would read about .5-.8 when forward only is true. The coordinator approved the change and amended the rule in `tasks.csv` (6f36c485) before scoring.

## Units

Adjacent words on a paragraph's first line. Lines and `<%>` marks are T760's, words are as written (T762's loader, nothing dropped for rare glyphs). The ending is the last glyph and the rest is the body. Pairs are dropped at a drawing gap, when the first word has one glyph, and when `?` is in the first word or opens the next. The loader drops each first-line ending before anything is counted.

| Count | ZL3b | IT2a |
|---|---|---|
| First-line pairs | 5,745 | 5,881 |
| Later-line pairs | 22,908 | 22,785 |
| Used, body seen 1+ times on later lines (filed) | 4,048 | 4,203 |
| Used, body seen 5+ times (beside) | 3,229 | 3,337 |

A body never seen on later lines has no model, so its pair is not used.

## Models, per A and B, from later lines

- P(e | body): counts.
- P(s | e), with s the next word's first glyph: counts, smoothed by one unit of the overall share of s.
- Both ends: B(e) ∝ P(e | body) P(s | e).
- Forward only: F(e) ∝ B(e) / Z_e, where Z_e = Σ_s P(s | e) w(s). w is the first-line tilt on next words, fitted so that the model returns the first lines' counts of s (100 rounds).
- s = Σ_e (O_e − F_e)(B_e − F_e) / Σ_e (B_e − F_e)², on ending counts summed over pairs and both languages. 99% page bootstrap, 2,000 draws, Random(777), w held fixed.

## Gate

20 planted copies under each model, endings drawn given each pair's real body and s. A copy is told apart when the verdict rule returns its own model. 16 of 20 are needed under both, in ZL3b and IT2a.

| Reading | Body seen | SE of s | Best reachable SE | Told apart: forward only | Told apart: both ends |
|---|---|---|---|---|---|
| ZL3b | 1 | 2.56 | 0.73-0.83 | 1 of 20 | 0 of 20 |
| ZL3b | 5 | 1.98 | 0.71-0.78 | 1 of 20 | 0 of 20 |
| IT2a | 1 | 2.16 | 0.61-0.68 | 0 of 20 | 0 of 20 |
| IT2a | 5 | 1.59 | 0.58-0.64 | 0 of 20 | 0 of 20 |

**Untestable.** The endings are not scored, and the control on line-final words is not run.

The fixture plants a large shift, and the same gate passes it.
