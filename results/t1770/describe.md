## T1770 descriptive checks

### Solver languages: the joined letter string

The solver joins words, then splits after 30,000 of them into head (test text) and tail (letter model).

| Language | Words old / fixed | Same letter string | Head letters old / fixed | Letters crossing the split |
|---|---|---|---|---:|
| Arabic | 440,470 / 435,147 | yes | 124,163 / 125,745 | 1,582 |
| Turkish | 458,136 / 450,929 | yes | 179,503 / 183,258 | 3,755 |

Same word list under both readers: Latin, Italian, German, French, Spanish, Portuguese, Czech, Polish, Hungarian, Croatian, Dutch, Greek, Hebrew, English.

### Language selection

| Words needed | Picked old | Picked fixed | Only old | Only fixed |
|---:|---:|---:|---|---|
| 40,000 | 81 | 81 | none | none |
| 50,000 | 80 | 80 | none | none |
| 80,000 | 79 | 79 | none | none |

T1767, T1768 and T1769 pick at 40,000; T411 at 50,000; T392 at 80,000.
