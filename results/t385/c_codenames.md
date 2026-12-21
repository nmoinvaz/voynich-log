# T385c: B one-offs as code names or nulls

Rules fixed in nmoinvaz/voynich-log#29 before the run. Mid-line B hapax tokens scored as T337 E1 / T338; high = top 20%, low = bottom 50%. X/df against an even rate per mid-line word; Delta = X/df(high) - X/df(low, subsampled to high's size, 200 draws). Null: labels permuted among high + low tokens, 2000 times (20 low subsamples each). Controls plant 1% of B tokens as unique gibberish.

### Rules (copied from the pre-registration in #29)

- Name-like if Delta > 0 with p < .01. Null-like if Delta < 0 with p < .01. Else undecided.
- Controls: 1% of B tokens planted as unique gibberish at random in-line gaps on all pages must come out null-like. The same number planted on a random 20% of pages must come out name-like.
- Why the null control fails: planted nulls fill only 74 of the 434 high tokens in ZL (17%). Their own X/df is .92 (even), while the real high tokens sit at 2.11. The real high group's page concentration swamps a 1% plant.


| Transcription | Text | High / low tokens | Pages | X/df high | X/df low | Delta | p (Delta > 0) | p (Delta < 0) | Outcome |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| ZL | Control: 232 nulls at random gaps, all pages | 434 / 1084 | 82 | 1.95 | 1.26 | +0.69 | 0.0050 | 0.9955 | name-like |
| ZL | Control: 232 names on 16 pages (20%) | 442 / 1100 | 82 | 2.41 | 1.22 | +1.15 | 0.0005 | 1.0000 | name-like |
| ZL | Voynich B | 404 / 1008 | 82 | 2.33 | 1.28 | +1.05 | 0.0010 | 0.9995 | name-like |
| IT2a | Control: 230 nulls at random gaps, all pages | 442 / 1105 | 82 | 2.44 | 1.34 | +1.11 | 0.0005 | 1.0000 | name-like |
| IT2a | Control: 230 names on 16 pages (20%) | 446 / 1113 | 82 | 2.85 | 1.34 | +1.50 | 0.0005 | 1.0000 | name-like |
| IT2a | Voynich B | 412 / 1029 | 82 | 2.86 | 1.34 | +1.52 | 0.0005 | 1.0000 | name-like |

- Rule: name-like if Delta > 0 with p < .01; null-like if Delta < 0 with p < .01; else undecided. Controls must come out null-like and name-like.
- Controls: ZL: FAIL; IT2a: FAIL
- Verdict: control-failed (ZL: name-like; IT2a: name-like)

## Exploratory: by section and position in the line

| Transcription | Section | Mid-line tokens | High | Low | High per 1,000 | Low per 1,000 |
|---|---|---:|---:|---:|---:|---:|
| ZL | B | 4,750 | 65 | 195 | 13.7 | 41.1 |
| ZL | C | 303 | 8 | 17 | 26.4 | 56.1 |
| ZL | H | 2,693 | 78 | 147 | 29.0 | 54.6 |
| ZL | S | 8,653 | 222 | 559 | 25.7 | 64.6 |
| ZL | T | 1,679 | 31 | 90 | 18.5 | 53.6 |
| IT2a | B | 4,751 | 55 | 192 | 11.6 | 40.4 |
| IT2a | C | 306 | 5 | 16 | 16.3 | 52.3 |
| IT2a | H | 2,678 | 91 | 159 | 34.0 | 59.4 |
| IT2a | S | 8,508 | 229 | 566 | 26.9 | 66.5 |
| IT2a | T | 1,638 | 32 | 96 | 19.5 | 58.6 |

Mean relative position inside the line's middle words (0 = second word, 1 = second-to-last): ZL: high 0.471, low 0.504; IT2a: high 0.486, low 0.509
