## T628 controls

1. Split one-off counts equal T592's `point` in every draw of every text: pass.
2. Planted page-local text: share >= 1.5 x the model's in both sections: FAIL (A 1.24x, B 1.88x).
3. Words shuffled across the section: within 10% of the model's: pass (A -7.8%, B +3.9%).

| Text | Section | Share with a local part | Lowest | Highest | Split one-offs | With local part | One-offs | Empty draws |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| model | A | 11.8% | 2.2% | 22.8% | 91 | 10 | 1231 | 0 |
| model | B | 31.5% | 6.7% | 61.6% | 70 | 22 | 924 | 0 |
| planted | A | 14.7% | 0.0% | 30.6% | 39 | 6 | 526 | 0 |
| planted | B | 59.3% | 17.1% | 84.8% | 36 | 21 | 406 | 0 |
| flat | A | 10.9% | 3.6% | 24.5% | 89 | 10 | 1243 | 0 |
| flat | B | 32.7% | 4.5% | 60.7% | 74 | 24 | 939 | 0 |

Controls: FAILED, the Voynich is not scored.
