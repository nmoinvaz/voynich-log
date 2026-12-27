## T1843 controls

| # | Control | Result | Pass bar | Pass |
|---|---|---|---|---|
| 1 | No glances against T1840's combined B seed 720 | 29/29 fields equal, lines equal | all equal | yes |
| 2 | Wrong key, page scribe g = 1, B seed 700 | 9.0% read (right key 98.86%) | under 50% | yes |
| 3 | Lines shuffled inside paragraphs, 20 times | mean abs MI z 0.83 (unshuffled 9.1) | at most 2 | yes |
| 4 | Words shuffled inside lines | edge MI excess +0.0031 (unshuffled +0.183) | absolute value at most .01 | yes |
| 5 | The habit acts and the text still reads | 11712 of 24747 glances changed a spelling; 98.86% read | some changed; 99% read | NO |
