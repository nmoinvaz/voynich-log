## T521 controls

Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.

### 1. h = 0

B against T509 seeds 480-484: 5/5 byte-identical.
A against T489 f .06 seeds 1-5: 5/5 byte-identical.

### 2. Planted near-repeats (rate .2), B

| Seed | Near-repeat excess |
|---:|---:|
| 480 | +405.4% |
| 481 | +387.6% |
| 482 | +386.2% |
| 483 | +387.7% |
| 484 | +392.5% |

All above 0: True

### Fit on B, seeds 480-482

| h | Near-repeat excess, median | Reader, lowest | T448 missed, median |
|---:|---:|---:|---:|
| 0 | -12.5% | 99.44% | 3 |
| 0.1 | +13.5% | 99.33% | 5 |
| 0.25 | +49.4% | 99.18% | 4 |
| 0.5 | +106.1% | 98.76% | 5 |
| 0.75 | +141.2% | 98.48% | 5 |
| 1.0 | +130.0% | 98.17% | 6 |

Eligible h: [0.1, 0.25]. Chosen: 0.1.

### 3. Reader on the verdict seeds, h = 0.1

| Layout | Seed | Recovered |
|---|---:|---:|
| B | 530 | 99.39% |
| B | 531 | 99.39% |
| B | 532 | 99.39% |
| B | 533 | 99.37% |
| B | 534 | 99.38% |
| A | 530 | 99.57% |
| A | 531 | 99.46% |
| A | 532 | 99.36% |
| A | 533 | 99.52% |
| A | 534 | 99.58% |

All at 99% or more: True
