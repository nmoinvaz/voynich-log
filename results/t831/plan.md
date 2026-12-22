# T831 plan (frozen before any run)

Question: do Voynich words contain immediate repeats of a multi-glyph chunk (abab, abcabc) more than a glyph-chain null predicts? Issue #434, seed `Random(f"831:{label}")`.

## Units and statistic
- Tokens: every word `[a-z]+` on every line (paragraph, label, ring) of ZL3b V0 and IT2a, taken from `<f..>` pages with text. Section = the page's `$I` tag.
- Glyphs: `ch`, `sh`, then single letters (regex `ch|sh|[a-z]`). Latin controls use single letters. No reading or decoding.
- Square: a chunk x of 2 or 3 glyphs written twice in a row, with x not one glyph repeated (`aa`, `eee` are not chunks). The per-token indicator is 1 if the token has any square, so a longer square holding the shorter one is counted once.
- S = share of tokens with indicator 1.

## Null
- Per group (section for the manuscript, the whole text for each control): an order-1 glyph chain with a start state and an end state, fit on that group's tokens.
- Each token is redrawn to its own length. The first glyph comes from the start row, each next glyph from the previous glyph's row, and the last glyph is weighted by the chance that the word ends after it.
- 1,000 simulated corpora; S0 = their mean S; Q = S / S0; tail = number of simulated S at or above S.
- Call (supported-like): Q >= 1.25 and tail <= 10.

## Rule (manuscript)
- supported: called in both ZL3b and IT2a.
- refuted: Q within .90 to 1.10 in both.
- otherwise undecided.
- A failed gate is untestable and a failed control is control-failed; then no manuscript S is computed until the coordinator rules.

## Gates (per reading, before any manuscript S; nothing below touches the manuscript S)
Plants are made on simulated corpora, not on the manuscript, so the manuscript S cannot help or hide a plant.
- Detector self-test on hand-made words (abab yes, ababab yes, abcabc yes, eeee no, aa no, abcab no).
- Plant: on each of 1,000 fresh simulated corpora, double a random 2 or 3 glyph chunk (not one repeated glyph) in random square-free tokens until S >= 1.25 S0. Called in >= 800 of 1,000.
- Scramble: each of the 1,000 simulated corpora in turn replaces the manuscript and is judged against the other 999: calls <= 20.
- Reversal: reversing every word leaves S exactly unchanged on a simulated corpus and on the manuscript tokens (only the equality is reported).
- Info: plant of +25% of S0 added on top of the draw's own S (call rate), and the tail-only call rate.

## Controls (per control, before any manuscript S; manuscript S not touched)
- T795's 20 Timm texts, each its own group: none called (Q >= 1.25 and tail <= 10).
- Latin Bible words from T207's cut, the first 38,000 tokens, letters as glyphs: not called. A failure is reported as control-failed and not tuned.
- Latin plus plant (square-free random tokens doubled until S >= 1.25 S0): called in >= 800 of 1,000.

## Beside, no verdict
- Order-2 chain null (same 1,000 draws).
- Language A and B apart (S, S0, Q for tokens tagged `$L`).
- Types: the first token of each distinct word against the same null.
- The stored Naibbe Pliny ciphertext (`voynich_20261028/controls/generated/naibbe_ciphertext.txt`) under the same null.

## Files
`scripts/t831_squares.py` (STEP: reader | gates | controls [k/n] | merge | score), `scripts/t831_graph.py`. `score` refuses if this file changed or the gate and control files are missing or failed.
