# T827: does the page-turn echo have a direction?

Issue 430. Verdict: **control-failed**. The manuscript D was never computed.

The stored Timm text gives 53 transitions and the control showed D -4 (p .88). The ZL3b plant gate reached 534 of 1,000 against a bar of 800. Both bars stayed as filed.

| Check | Result | Bar | Verdict |
|---|---|---|---|
| ZL3b plant, alpha .0125 | 534/1000 (997 at .05) | 800 | fail |
| IT2a plant, alpha .05 | 958/1000 (187 at .0125) | 800 | pass |
| ZL3b scramble at .0125 | 4/1000 (20 at .05) | 30 | pass |
| IT2a scramble at .0125 | 2/1000 (16 at .05) | 30 | pass |
| Reversal, both readings | exact | exact | pass |
| Timm stored text, 53 transitions | D -4, p .88 | D > 0, p <= .05 | fail |
| Latin, 477 transitions | D 0, p .58 | not called | pass |
| Timm, T795's 20 texts, 2,692 transitions (added) | D +295, p < .0001 | info | the test sees a generator |
| Within-page offset ZL3b, 3,423 pairs | D +6, p .43 | info | none |
| Within-page offset IT2a, 3,425 pairs | D +4, p .46 | info | none |

Reader check against T294 (forward counts only): ZL3b 225 transitions, 5 exact, 25 one-edit, 0 of 17 quire joins, 208 within-quire. IT2a 224 transitions, 207 within-quire.

Files: `plan.md` (frozen, `plan.sha256`), `gates.csv`, `controls.csv`, `logs/`. `scores.csv` and `verdicts.csv` do not exist. No graph: there is no D to plot.
