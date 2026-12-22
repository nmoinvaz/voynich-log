## T584 controls

Run 1 (kept in `controls_run1_FAILED.md`) failed control 3 for hand 3 B on split share (10 of 100). Cause: a page bootstrap of 14 pages can draw every page twice, so no word is used once and split share is 0/0; the percentile became NaN and read as no overlap. This run drops undefined draws and counts them. The change was made after seeing the failure.

Units over the 3,000-token floor: 1 A: 10,447 tokens, 112 pages; 2 B: 10,773 tokens, 46 pages; 3 B: 10,893 tokens, 28 pages
Smallest unit 10,447 tokens. Pages whose zl_lines language differs from ZL3b `$L`: 0.

### 1. Loader reproduces T544's Voynich A and B

- A: tokens 11,194, edge +0.138399, singleton 0.687617, split 0.332424; differences from T544 tokens +0.0e+00, edge +0.0e+00, single +0.0e+00, split +0.0e+00: ok
- B: tokens 22,996, edge +0.249515, singleton 0.678789, split 0.411892; differences from T544 tokens +0.0e+00, edge +0.0e+00, single +0.0e+00, split +0.0e+00: ok

### 2. Vectorized measures against the originals

- 1 A: singleton 0.682508 / 0.682508; split 0.315556 / 0.315556; edge +0.13998 / +0.14010: ok
- 2 B: singleton 0.675062 / 0.675062; split 0.312538 / 0.312538; edge +0.26590 / +0.26615: ok
- 3 B: singleton 0.689869 / 0.689869; split 0.270488 / 0.270488; edge +0.24926 / +0.24884: ok
- all A: singleton 0.687617 / 0.687617; split 0.332424 / 0.332424; edge +0.13840 / +0.13901: ok
- all B: singleton 0.678789 / 0.678789; split 0.411892 / 0.411892; edge +0.24951 / +0.24963: ok

### 3. Registered control: a unit's two random page halves, 100 splits, 1,000 draws per half

- 1 A: halves overlap on edge excess 98/100, on split share 100/100 (need 95); draws with no word used once, dropped: 0 of 200,000: ok
- 2 B: halves overlap on edge excess 95/100, on split share 100/100 (need 95); draws with no word used once, dropped: 4 of 200,000: ok
- 3 B: halves overlap on edge excess 99/100, on split share 100/100 (need 95); draws with no word used once, dropped: 236 of 200,000: ok

### 4. Positive control: hand 1 A against hand 2 B on edge excess (added in the plan)

- 1 A edge 90% interval +0.1435 to +0.1734; 2 B +0.2545 to +0.3064: disjoint, detects

Controls: passed.
