# T384b: are the commonest words written whole from memory, exempt from the junction?

**Question.** A scribe who knows his commonest code words by heart might write them whole, without consulting the key. If the junction comes from looking up a first-glyph column, those words would not bend their first glyph to the previous ending.

**Measure (rule posted on #28 before the run).**
- In-line pairs. Only rests seen at least 10 times with at least 2 first glyphs, split into thirds of token mass: H, M and L.
- share = the junction's gain in predicting the first glyph given the rest, divided by the first glyph's entropy given the rest. Cross-fitted on page halves.
- ρ = share(H) / share(L), with a 95% page bootstrap interval (300 resamples).
- Controls redraw first glyphs among each rest's own alternatives: with the global junction on every class (uniform), or not on H (exempt).
- Script: `scripts/t384_memorized.py`. Tables: `memorized_ZL3b.md` and `memorized_IT2a.md`.

| Cell | H rests (top) | Uniform surrogates ρ | Exempt surrogates ρ | Voynich ρ (95%) | Shares H / M / L | Verdict by rule |
|---|---|---|---|---|---|---|
| ZL A | aiin, ol, y, or, ey | .67–.93 | −1.11 to −.60 | 1.83 (1.11 to 4.72) | .031 / .030 / .017 | common words bend more |
| ZL B | edy, l, r, ey, aiin, ol, iin, ar, … (12) | .90–1.43 | −1.03 to −.89 | 1.01 (.71 to 1.40) | .042 / .038 / .041 | uniform |
| IT2a A | aiin, ol, y, or, ey | .79–1.24 | −1.00 to −.67 | 1.07 (.64 to 2.35) | .022 / .025 / .020 | uniform |
| IT2a B | edy, l, r, ey, aiin, ol, iin, ar, … (13) | .83–1.07 | −1.03 to −.78 | .98 (.67 to 1.43) | .041 / .036 / .042 | uniform |

**Controls pass in all four cells.** Every exempt seed falls below every uniform seed, with means about 1.9 apart. Exempt surrogates go negative, because applying the junction to words that ignore it makes their first glyphs harder to predict.

**Verdict: refuted.** The commonest words are not exempt. In every cell the Voynich ρ sits far above the exempt range (lower bounds .64 to 1.11 vs exempt at most −.60).
- In B, common and rare words bend alike in both transcriptions (ρ 1.01 and .98).
- In A, ZL says common words bend more and IT2a says alike. The posted rule needs A and B to agree in ZL, so the overall label is "no exemption", not "uniform".
- The previous ending explains only 2–4% of a first glyph's freedom given the rest of the word, and that share is the same for *aiin* or *edy* as for rests seen 10–40 times.
- So the first glyph is chosen anew for each token, however familiar the word. A whole-word nomenclator, with fixed code words for the commonest plaintext words, would not do this.
