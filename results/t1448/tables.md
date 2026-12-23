### logged-era reading (braces deleted)

| Text | Lines | Pairs | Last info | First info | Kept, seed 1 | 20 wraps: mean | P10 | P90 | min | max |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Italian A | 4,504 | 4,363 | 0.3% | 0.2% | 109% | 88% | 69% | 99% | 59% | 119% |
| Italian B | 3,428 | 3,288 | 0.2% | 0.2% | 72% | 87% | 72% | 105% | 53% | 130% |
| Latin A | 4,486 | 4,345 | 0.2% | 0.2% | 61% | 90% | 61% | 106% | 59% | 148% |
| Latin B | 3,422 | 3,281 | 0.2% | 0.2% | 47% | 85% | 45% | 146% | 39% | 161% |

| Voynich | Lines | Words/line | First | Last | Kept (pairs) |
|---|---:|---:|---:|---:|---:|
| A | 1,557 | 7.2 | 2.5% | 2.1% | -9% (1,443) |
| B | 2,467 | 9.3 | 3.9% | 2.6% | 6% (2,385) |

- T116 follows (all four means >= 80%): **yes** (Italian A 88.4%, Italian B 87.1%, Latin A 90.3%, Latin B 85.1%)
- T110 follows (all last info < 0.5%, and some text's 20 wraps reach <= 50% and >= 80%): **yes** (last info max 0.26%; straddling texts: Latin B)
- Literal T109/T110 rule per text: Italian A: kept 109%, last 0.3% -> ruled out (kept >= 80%); Italian B: kept 72%, last 0.2% -> neither; Latin A: kept 61%, last 0.2% -> neither; Latin B: kept 47%, last 0.2% -> explains (kept <= 50%)

### current reading (braces kept)

| Text | Lines | Pairs | Last info | First info | Kept, seed 1 | 20 wraps: mean | P10 | P90 | min | max |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Italian A | 4,509 | 4,368 | 0.3% | 0.3% | 74% | 87% | 67% | 109% | 62% | 117% |
| Italian B | 3,428 | 3,288 | 0.2% | 0.2% | 122% | 96% | 72% | 122% | 61% | 159% |
| Latin A | 4,506 | 4,365 | 0.2% | 0.2% | 77% | 86% | 60% | 103% | 58% | 156% |
| Latin B | 3,416 | 3,276 | 0.1% | 0.1% | 130% | 100% | 56% | 153% | 21% | 156% |

| Voynich | Lines | Words/line | First | Last | Kept (pairs) |
|---|---:|---:|---:|---:|---:|
| A | 1,557 | 7.2 | 2.5% | 2.1% | -6% (1,443) |
| B | 2,466 | 9.3 | 3.9% | 2.6% | 7% (2,384) |

- T116 follows (all four means >= 80%): **yes** (Italian A 87.3%, Italian B 95.5%, Latin A 86.5%, Latin B 99.9%)
- T110 follows (all last info < 0.5%, and some text's 20 wraps reach <= 50% and >= 80%): **yes** (last info max 0.26%; straddling texts: Latin B)
- Literal T109/T110 rule per text: Italian A: kept 74%, last 0.3% -> neither; Italian B: kept 122%, last 0.2% -> ruled out (kept >= 80%); Latin A: kept 77%, last 0.2% -> neither; Latin B: kept 130%, last 0.1% -> ruled out (kept >= 80%)

