| File | Result |
|---|---|
| t543.json values | 1,153 logged, 1,153 replayed, 0 differ |
| controls.md | byte-identical |
| italian_A_seed650.layout.json | byte-identical |
| italian_A_seed650.lines.jsonl | byte-identical |
| italian_B_seed650.layout.json | byte-identical |
| italian_B_seed650.lines.jsonl | byte-identical |
| pliny20_A_seed650.layout.json | byte-identical |
| pliny20_A_seed650.lines.jsonl | byte-identical |
| pliny20_B_seed650.layout.json | byte-identical |
| pliny20_B_seed650.lines.jsonl | byte-identical |
| t543.json | bytes differ, key order only (jobs finished in another order) |
| t543.md | byte-identical |
| t543.svg | byte-identical |
| t543.log | 94 and 94 lines; same lines when sorted: True |

| F614 and t543.md number | Logged | Replayed | Match |
|---|---|---|---|
| Verdict | favored | favored | yes |
| italian B misses per seed; median | 3,1,1,1,2; 1 | 3,1,1,1,2; 1 | yes |
| italian A misses per seed; median | 5,2,3,1,5; 3 | 5,2,3,1,5; 3 | yes |
| pliny20 B misses per seed; median | 2,1,2,2,2; 2 | 2,1,2,2,2; 2 | yes |
| pliny20 A misses per seed; median | 3,5,3,2,5; 3 | 3,5,3,2,5; 3 | yes |
| Reader, lowest and highest of 20 | 99.34%, 99.92% | 99.34%, 99.92% | yes |
| Split share B, medians It / Pl; Voynich | 28.2% / 24.3%; 41.2% | 28.2% / 24.3%; 41.2% | yes |
| Near-repeat B, medians It / Pl; Voynich | +31.5% / +30.9%; +29.4% | +31.5% / +30.9%; +29.4% | yes |
| Seeds missing near-repeats B, It / Pl | 1 / 1 | 1 / 1 | yes |
| Seeds missing word types B, It / Pl | 2 / 5 | 2 / 5 | yes |
| Split share A, medians It / Pl; Voynich | 11.4% / 9.8%; 33.2% | 11.4% / 9.8%; 33.2% | yes |
| Near-repeat A, medians It / Pl; Voynich | +64.0% / +50.8%; +24.9% | +64.0% / +50.8%; +24.9% | yes |
| Seeds missing near-repeats A, It / Pl | 5 / 5 | 5 / 5 | yes |
| Seeds missing word types A, It / Pl | 4 / 5 | 4 / 5 | yes |
| Seeds missing word-pair MI B, It / Pl | 5 / 3 | 5 / 3 | yes |
| Seeds missing word types, T533 Latin B / A | 4 / 5 | 4 / 5 | yes |
| T533 Latin A near-repeat median | +45.7% | +45.7% | yes |
| A slot-regular type share, medians It / Pl; Voynich | 58.3 / 59.1; 50.4 | 58.3 / 59.1; 50.4 | yes |
| h2 chars B, medians It / Pl; Voynich | 2.283 / 2.260; 1.996 | 2.283 / 2.260; 1.996 | yes |
| h2 chars A, medians It / Pl; Voynich | 2.338 / 2.323; 2.143 | 2.338 / 2.323; 2.143 | yes |
| Reader model words, Italian / Pliny held out | 40,007 / 343,835 | 40,007 / 343,835 | yes |
| Latin seed 600 lines and layout, B and A | {'B': [True, True], 'A': [True, True]} | {'B': [True, True], 'A': [True, True]} | yes |
| T518 controls pass | True | True | yes |
| Texts failing the reader or table checks | [] | [] | yes |
