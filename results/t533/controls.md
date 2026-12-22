## T533 controls

Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.

### 1 and 2. Earlier texts reproduced

| Setting | Against | Lines | Layout | Reader |
|---|---|---|---|---:|
| h 0, r 0.05 | t530/B_seed590 | byte-identical | byte-identical | 99.61% |
| h 0.5, r 0 | t525/card_B_seed560 | byte-identical | byte-identical | 99.27% |

### T518's own controls

1. Zattera's concordance, eight cells equal to the published counts: True (pass)
2. T463's ZL3b regular shares (tokens/types): A 80.1/49.0, B 84.7/49.1 (pass)
3. Shuffled floor: 28.5% against 86.6% (pass)


### Fit on B, seeds 480-482

| h | Near-repeat excess, median | Reader, lowest | T448 missed, median |
|---:|---:|---:|---:|
| 0.25 | +9.9% | 99.56% | 2 |
| 0.33 | +16.8% | 99.47% | 2 |
| 0.4 | +21.8% | 99.50% | 3 |

Eligible h: [0.25, 0.33, 0.4]. Chosen: 0.4 (Voynich B +29.4%).

### 3. Verdict seeds, h = 0.4: reader and tables

| Section | Seed | Recovered | Shared spellings | Entries with an edge changed | Entries changed, last quire | Habit occasions | No choice |
|---|---:|---:|---:|---:|---:|---:|---:|
| B | 600 | 99.52% | 0 | 0 | 103 | 10,656 | 30.2% |
| B | 601 | 99.56% | 0 | 0 | 109 | 10,457 | 30.0% |
| B | 602 | 99.44% | 0 | 0 | 110 | 10,499 | 30.5% |
| B | 603 | 99.43% | 0 | 0 | 102 | 10,531 | 30.6% |
| B | 604 | 99.48% | 0 | 0 | 103 | 10,471 | 30.1% |
| A | 600 | 99.55% | 0 | 0 | 123 | 5,296 | 20.9% |
| A | 601 | 99.64% | 0 | 0 | 135 | 5,245 | 20.5% |
| A | 602 | 99.59% | 0 | 0 | 126 | 5,137 | 21.3% |
| A | 603 | 99.54% | 0 | 0 | 121 | 5,240 | 20.3% |
| A | 604 | 99.58% | 0 | 0 | 121 | 5,159 | 20.1% |

All pass: True
