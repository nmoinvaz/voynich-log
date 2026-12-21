Closing summary (branch `runs/i59-t441`, head 3f76153). Full write-up in `results/t441/summary.md`; sources and hashes in `results/t441/research.md`; graph `results/t441/t441a.svg`.

None of these tests favors a newly made language over a cipher. A new script for a spoken language and invented roots in a natural grammar are both refuted as sources of the end lock. Friedman's a priori class code could not be tested by topic: both topic controls failed.

| Test | Question | Controls | ZL | IT2a | Verdict | Commit |
|---|---|---|---|---|---|---|
| T441a | Does a designed script (Hangul, Cherokee, Vietnamese syllables, Esperanto, Coptic, Armenian) reach the end lock with a word-sized vocabulary? | pass (positional finals +.192 / +.072) | V .774, T 2,537 | V .774, T 2,681 | none reaches (Korean blocks .831 only with 510 units per 10k) | 6fab130, 7641931 |
| T441b | Do words sharing first core symbols share pages, as in a class code? | **FAIL** (Roget code inside natural spread) | - | - | control-failed | 6a2901c |
| T441b3 | Same, pooled page information | **FAIL** (genus keeps .09-.17, species digit .06-.11) | - | - | control-failed | 0cefb73 |
| T441b2 (exploratory) | Can a synonym-merging class code make the local word reuse? | pass (Timm 1.11 > natural 1.05) | A 1.16, B 1.73 | A 1.21, B 1.43 | beyond a class code; B inside natural spread | f4d2117, dee3de5 |
| T441c | Do invented roots in natural grammar split common and rare words? | **FAIL** (.022-.038 inside natural .008-.064) | - | - | control-failed | fc2ba41 |
| T441c, rule 2 | Can invented roots in natural grammar make the end lock? | same texts | V .777 | | no (MF .36-.42) | fc2ba41 |
| T441c2 (descriptive) | Does Hildegard's coinage habit lock word ends? | pass (gloss lists match Bible types) | labels .547 | labels .539 | falls short (.344; her Latin glosses .334) | 52b7e1a, f59a3db |
| T441e | Does Enochian running text (Keys 1-19) lock word ends? | pass (final-s lift +.088) | V .777 | | falls short (.324) | 7a9f140, 9c0f409 |
| T441d | Do content words ignore Zipf's law of abbreviation? | **FAIL** at A | - | - | control-failed | b758f33 |

Correction for F055: across five Bible stretches, natural B-size ratios reach 1.97, so Voynich B's local reuse is inside the natural spread. Only A (1.16 / 1.21) exceeds all 30 natural stretches (max 1.05).

Open leads: a longer Enochian text for local reuse; Wilkins' 1668 Lord's Prayer at type level; a Beck-style dictionary code against T395's slot ties; a better-powered class-code test.
