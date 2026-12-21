**Plan: test 1, Galen degree slot (rule fixed before Voynich scoring)**

Prior work: archive S129 (`research/2026-12-15-formule-des-simples`) already refuted four fixed whole words giving both qualities in the first 12 groups of half the herbal pages (best 20/95 IT, bar 48). It left open homophones, adapted ends and inflection. This test covers those under our structure (one glyph at each end adapts to the neighbours), and adds the degree slot.

- Question: do herbal page heads hold a small closed set of units, recurring from page to page, beyond the display register every paragraph head has?
- Units: word cores (first and last glyph removed, words of 3+ glyphs), primary; whole words, secondary.
- Statistic: window = first 12 words of a paragraph, one per page. h(x) = pages whose window holds x; E(x) = same from random 12-word windows elsewhere on the same pages (200 draws). T = sum of the 16 largest h(x) - E(x), per page; z vs the null draws scored the same way. D = T(herbal page heads) - max(T(herbal second-paragraph heads), T(other sections' page heads)), each on 40-page random subsets (20 subsets).
- Positive controls: Pliny NH 20-27 chapters poured into the Voynich herbal layout with a 7-word formula ("calida/frigida est et sicca/humida in primo..quarto gradu") planted after the first 1-3 words on 80% of pages; (a) plain spelling, (b) 3 homophones per word with random first and last letters. Negative controls: plain Pliny poured (reference for the formula's added excess); Latin Bible 200-word chunks poured.
- Control check: (a) z >= 4 in both modes, (b) z >= 4 in core mode, Bible chunks z < 3 in both. Else control-failed.
- Rule (per mode): supported if herbal page heads z >= 4 and D >= half the planted excess ((b) minus plain Pliny, subset T); refuted if D <= a quarter of it or z < 2; else undecided. ZL and IT2a.
- Script: `scripts/t386_galen_slot.py`

**Test 9 result (posted in full later):** refuted in both transcriptions. The lag-1 word excess is there (u1 - u2 = +.010), but runs do not continue: K = -.006 (ZL, CI -.018 to +.005), -.005 (IT2a); planted runs at the same excess give +.113, single words +.004.
