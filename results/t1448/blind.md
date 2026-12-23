# Blind pass (before reading t109_112.py or t113_116.py)

`python -I -B scripts/t1448_blind.py (named t1448_recount.py when committed as the blind pass) DL OUT` with the defaults of that commit (brace=delete, unit=glyph, space=no, 30,000 words, pairs within a page, 200 shuffles, 20 seeds). Raw: blind.json.

| Row | Target | Blind |
|---|---:|---:|
| Voynich A lines / pairs | 1,557 / 1,443 | 1,557 / 1,443 |
| Voynich B lines / pairs | 2,467 / 2,385 | 2,467 / 2,385 |
| Voynich A, B words per line | 7.2, 9.3 | 6.91, 9.27 |
| Voynich A first / last info | 2.5% / 2.1% | 2.8% / 2.3% |
| Voynich B first / last info | 3.9% / 2.6% | 4.0% / 2.6% |
| Latin A wrapped lines | 4,486 | 5,899 |
| Italian A wrapped lines | 4,504 | 4,713 |
| Latin B wrapped lines | 3,422 | 3,971 |
| Italian B wrapped lines | 3,428 | 3,190 |
| Last info (Latin A, Italian A, Latin B, Italian B) | .2 .3 .2 .2 % | .21 .25 .15 .18 % |
| Mean kept over 20 seeds | 90 88 85 87 % | 83 99 76 100 % |

Pairs within a page (not within a paragraph, as plan.md said) were adopted after the paragraph reading gave 1,323 and 1,992 against the report's 1,443 and 2,385 (lines minus 114 A pages and 82 B pages); this is a fitted convention. Wrapped line counts do not match under any of the toggles tried (unit=char, space=yes); the target's Latin and Italian line counts agree within 0.4%, mine differ by 5% to 25%.
