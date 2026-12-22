## T586 controls

### 1. Shuffle calibration (fresh within-page shuffles against the 2,000-draw null)

| Lang | Measure | Subset | In [-2, 2] of 200 | Share of 2,000 | Pass |
|---|---|---|---:|---:|---|
| A | opening MI | all (primary) | 194 | 0.958 | yes |
| A | opening MI | diff | 195 | 0.963 | yes |
| A | opening MI | within | 191 | 0.952 | yes |
| A | opening MI | within_diff | 191 | 0.950 | yes |
| A | opening MI | across | 194 | 0.957 | yes |
| A | opening MI | across_diff | 193 | 0.954 | yes |
| A | opening MI | l1 | 189 | 0.956 | yes, by the 2,000-draw reading |
| A | opening MI | later | 187 | 0.954 | yes, by the 2,000-draw reading |
| A | opening MI | nogal | 190 | 0.955 | yes |
| A | opening MI | nogal_diff | 192 | 0.953 | yes |
| A | closing -> opening MI | all (primary) | 195 | 0.955 | yes |
| A | closing -> opening MI | diff | 196 | 0.959 | yes |
| A | closing -> opening MI | within | 190 | 0.955 | yes |
| A | closing -> opening MI | within_diff | 195 | 0.957 | yes |
| A | closing -> opening MI | across | 194 | 0.949 | yes |
| A | closing -> opening MI | across_diff | 196 | 0.952 | yes |
| A | closing -> opening MI | l1 | 188 | 0.960 | yes, by the 2,000-draw reading |
| A | closing -> opening MI | later | 188 | 0.953 | yes, by the 2,000-draw reading |
| A | closing -> opening MI | nogal | 192 | 0.958 | yes |
| A | closing -> opening MI | nogal_diff | 197 | 0.960 | yes |
| B | opening MI | all (primary) | 197 | 0.964 | yes |
| B | opening MI | diff | 196 | 0.963 | yes |
| B | opening MI | within | 194 | 0.961 | yes |
| B | opening MI | within_diff | 195 | 0.957 | yes |
| B | opening MI | across | 190 | 0.949 | yes |
| B | opening MI | across_diff | 195 | 0.953 | yes |
| B | opening MI | l1 | 184 | 0.954 | yes, by the 2,000-draw reading |
| B | opening MI | later | 197 | 0.960 | yes |
| B | opening MI | nogal | 192 | 0.957 | yes |
| B | opening MI | nogal_diff | 195 | 0.955 | yes |
| B | closing -> opening MI | all (primary) | 194 | 0.949 | yes |
| B | closing -> opening MI | diff | 193 | 0.959 | yes |
| B | closing -> opening MI | within | 194 | 0.947 | yes |
| B | closing -> opening MI | within_diff | 192 | 0.953 | yes |
| B | closing -> opening MI | across | 192 | 0.946 | yes |
| B | closing -> opening MI | across_diff | 194 | 0.948 | yes |
| B | closing -> opening MI | l1 | 192 | 0.956 | yes |
| B | closing -> opening MI | later | 189 | 0.948 | yes, by the 2,000-draw reading |
| B | closing -> opening MI | nogal | 196 | 0.954 | yes |
| B | closing -> opening MI | nogal_diff | 193 | 0.960 | yes |

### 2. Reproduction of F325 and STRUCTURE.md

| Item | Lang | Logged | This run | Match |
|---|---|---:|---:|---|
| line start -> next line start F F MI z | A | 15.3 | 15.3 | yes |
| line end -> next line start L F MI z | A | -1.3 | -1.3 | yes |
| word i -> word i+1 L L MI z | A | 0.5 | 0.5 | yes |
| same opening O/E | A | 0.48 | 0.48 | yes |
| two lines down same-glyph O/E | A | 1.2 | 1.20 | yes |
| same word twice O/E | A | 0.94 | 0.94 | yes |
| line start -> next line start F F MI z | B | 11.6 | 11.6 | yes |
| line end -> next line start L F MI z | B | 0.8 | 0.8 | yes |
| word i -> word i+1 L L MI z | B | 7.9 | 7.9 | yes |
| same opening O/E | B | 0.77 | 0.77 | yes |
| two lines down same-glyph O/E | B | 1.21 | 1.21 | yes |
| same word twice O/E | B | 0.89 | 0.89 | yes |

### 3. Planted few-pair habit (20 datasets per language)

| Lang | Five cells all in top ten | Joint rule met | Median top-ten share | Median MI z | Median concentration | Control 95th pct |
|---|---:|---:|---:|---:|---:|---:|
| A | 18/20 | 18/20 | 2.85 | 6.4 | 0.396 | 0.255 |
| B | 20/20 | 20/20 | 2.34 | 13.8 | 0.482 | 0.258 |

The plan fixed no run fraction for control 3; found in at least 18 of 20 planted datasets is the reading used (set after seeing the counts).

### Power of the across-start comparison

| Lang | Measure | Across-start pairs | Median z, inside-paragraph pairs subsampled to that size |
|---|---|---:|---:|
| A | opening MI | 120 | 1.5 |
| A | closing -> opening MI | 120 | -0.1 |
| B | opening MI | 396 | 3.0 |
| B | closing -> opening MI | 396 | 0.2 |

Control 1 True, control 2 True, control 3 True. **Controls pass: True**
