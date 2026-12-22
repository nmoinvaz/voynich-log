## T531 controls

Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.

| Control | Result | Pass |
|---|---|---|
| h 0, r 0, f .06: T509 B seed 480 | lines identical, layout identical | yes |
| r .05, h 0: T522 B seed 540 | lines identical, layout identical | yes |
| h .5, r 0: T525 card B seed 560 | lines identical, layout identical | yes |
| h 0, r 0, f .15: T524 A seed 550 | lines identical, layout identical | yes |
| Planted near-repeats (rate .2) | excess +405.4% | yes |
| T518 classifier controls | 1. Zattera's concordance, eight cells equal to the published counts: True (pass); 2. T463's ZL3b regular shares (tokens/types): A 80.1/49.0, B 84.7/49.1 (pass); 3. Shuffled floor: 28.5% against 86.6% (pass) | yes |
