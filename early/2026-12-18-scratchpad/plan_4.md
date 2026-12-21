**Plan: test 4, planet-day cycle (rule fixed before Voynich scoring)**

Prior work: archive S110 (decan rulers vs zodiac labels) and the seven-planet label studies (Oshfdk 2023 proposal, `research/2026-11-18-sept-astres`) work on labels; T365 found no word opens more than 5% of a section's paragraphs (285 star paragraphs: 2%), so a fixed-spelling day name does not head paragraphs. This test looks for a cycle anywhere in the running text.

- Question: is there a 7-member unit set whose members follow one another in a fixed cyclic order through the B, S, A, C, Z paragraph text?
- Units: whole words and cores (first and last glyph removed); candidates with 6-150 tokens.
- Statistic: n(a, b) = line pairs (same page, b's line 1-4 lines after a's). s(a, b) = (n(a,b) - n(b,a)) / sqrt(n(a,b) + n(b,a) + 1). S = best sum of s over a directed simple 7-cycle with every edge s >= 1 (beam search). Null: lines permuted within page among lines of the same kind (paragraph first, last, other), 100 draws; keeps line-position vocabulary and in-line order, breaks order across lines.
- Positive control: 7 new units planted into the Voynich lines in cyclic order, one every 8-36 words, 16 cycles in one stretch (5 seeds; fixed spelling for whole mode, random end glyphs for core mode); 8 cycles reported for power. Must be found (z >= 3 and >= 5 of the 7 in the best cycle) in >= 4 of 5 seeds per mode.
- Negative control: Latin Bible poured into the same lines, z < 3 per mode.
- Rule: supported if the Voynich reaches z >= 3 in either mode; refuted if z < 2 in both; else undecided. ZL and IT2a. Blind to cycles whose members sit more than 4 lines apart.
- Script: `scripts/t386_planet_cycle.py`

**Test 1 result:** refuted in both transcriptions. Herbal page heads are barely more head-specific than random blocks (z 2.4 core ZL, 2.2 IT2a), less than plain Pliny chapters (7.3), and no more than second-paragraph heads or other sections' page heads (D = -.14 core, bar for support +1.31).
