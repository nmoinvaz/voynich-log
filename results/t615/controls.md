## T615 controls

1. T592's (p) values reproduced (Voynich, Random(592), 20 draws, 5 sizes) and T595's whole-section split share: pass ({'Voynich A': True, 'T595 A 980 whole': True, 'Voynich B': True, 'T595 B 980 whole': True}).

2. Planted page-local vocabulary: (w) more than 10% below (p) at 4,000 words in both sections: FAIL (A -2.5%, B -14.0%).
3. Words shuffled across the section: (p) and (w) within 10% at 4,000 words in both sections: pass (A +1.3%, B -0.9%).

| Text | Mode | 1,000 | 4,000 | 8,000 |
|---|---|---:|---:|---:|
| planted T595 A 980 | (p) | 2.3% | 7.5% | 12.1% |
| planted T595 A 980 | (w) | 2.2% | 7.3% | 11.9% |
| planted T595 B 980 | (p) | 1.8% | 9.0% | 21.2% |
| planted T595 B 980 | (w) | 2.3% | 7.8% | 19.5% |
| flat T595 A 980 | (p) | 2.1% | 7.1% | 11.6% |
| flat T595 A 980 | (w) | 2.2% | 7.2% | 11.5% |
| flat T595 B 980 | (p) | 2.4% | 8.3% | 19.7% |
| flat T595 B 980 | (w) | 2.4% | 8.2% | 19.7% |

Controls: FAILED, the Voynich is not scored.
