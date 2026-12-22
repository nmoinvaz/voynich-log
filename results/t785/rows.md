# T785 rows to correct

`findings.csv` is untouched. "New" is the as-written value from the `rare` reading. F124 uses the logged-era brace reader so it compares like with like. No verdict column changes. Two calls change (F203 A, F415 test 4) and are marked.

| File | id | Column | Old | New |
|---|---|---|---|---|
| findings.csv | F084 | finding | 82% (A) and 87% (B) | 83% (A) and 87% (B) |
| findings.csv | F124 | key_numbers | A 4.9% vs 12.3% (0.39x), B 8.1% vs 14.4% (0.56x) | A 4.9% vs 12.2% (0.40x), B 8.0% vs 14.4% (0.56x) |
| findings.csv | F159 | key_numbers | splittable A 50.7% vs 63.0%, B 51.2% vs 77.2% | splittable A 46.7% vs 61.8%, B 50.6% vs 77.1% |
| findings.csv | F203 | finding | In A, length and p/f explain the second-word one-offs (gap 1.7 points, under the 3-point bar). In B they don't (7.0 points) | In A, the gap is 3.3 points, over the 3-point bar, so length and p/f do not fully explain the second-word one-offs. In B it is 7.2 points |
| findings.csv | F203 | key_numbers | A 17.1% vs 15.4%; B 17.6% vs 10.6%; B other first-line words 14.6% | A 19.1% vs 15.8%; B 17.8% vs 10.6%; B other first-line words 14.7% |
| findings.csv | F296 | finding | exact 2.2% vs 1.0%, one-edit 11.1% vs 6.4% | exact 2.2% vs 0.9%, one-edit 10.2% vs 6.1% |
| findings.csv | F296 | key_numbers | next page 5/225 exact, 25/225 one-edit; random pages 45/4457 (1.0%), 286/4457 (6.4%) | next page 5/225 exact, 23/225 one-edit; random pages 41/4457 (0.9%), 274/4457 (6.1%) |
| findings.csv | F380 | finding | (z 4.1, 3.5) | (z 4.0, 3.8) |
| findings.csv | F380 | key_numbers | Pliny .230/.021; Dioscorides .250/.081; Macer .167/.067 (z 1.3); Bible chunks .115/.155 | Pliny .230/.029; Dioscorides .250/.063; Macer .167/.000 (z 2.8); Bible chunks .115/.148 |
| findings.csv | F415 | finding | core z 2.4 / 2.2, head excess D -.14 (support needed +1.31); z 2.4 vs 7.3 | core z 2.5 / 2.2, head excess D -.16 (support needed +1.33); z 2.5 vs 7.2 |
| findings.csv | F415 | key_numbers | core z 2.4 ZL / 2.2 IT2a; D -.14 vs +1.31; Pliny chapter openings z 7.3; planted formula z 55-71; Bible z 2.6 / .4 | core z 2.5 ZL / 2.2 IT2a; D -.16 vs +1.33; Pliny chapter openings z 7.2; planted formula z 59-73; Bible z 2.5 / .5 |
| findings.csv | F415 | controls | (add) | Test 4's Latin Bible control reads z 3.8 under the rare-glyph reader (gate < 3), so test 4 is control-failed for ZL; with the gate lifted the Voynich is unchanged (whole z -1.3, core 0.0) |
| findings.csv | F442 | finding | planted fade p .079, 32 pages | planted fade p .27, 32 pages |
| findings.csv | F442 | key_numbers | B K -3 p .48 (ZL) | B K -1 p .49 (ZL) |
| findings.csv | F442 | controls | (add) | Unplanted Latin control in B: p .031 under the rare-glyph reader (was .77), below the .05 bar |
| results/t386/summary.md | | test 9 row, ZL | midpoint +.059 | midpoint +.058 |
| results/t386/summary.md | | test 1 row, controls | z 55-71, Bible chunks z 2.6/0.4 | z 59-73, Bible chunks z 2.5/0.5 |
| results/t386/summary.md | | test 1 row, ZL | core z 2.4, D -.14 | core z 2.5, D -.16 |
| results/t386/summary.md | | test 4 row, ZL | whole z -1.3, core 0.0, refuted | control-failed (Latin Bible whole z 3.8) |
| results/t386/summary.md | | abab bullet | Planting each at 1% of lines gives 40-44 and 28-31 | Planting each at 1% of lines gives 35-44 and 29-31 |

No row changes for F123, F371 or F373. Their producers print identical tables under both readings.
