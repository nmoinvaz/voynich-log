## T449 exploratory: low copy rates, Pliny 20-27 heavy (not in the plan's grid; chosen after seeing the overshoot)

| p | k | A misses (per seed) | B misses (per seed) | near A | near B | one-edit A | one-edit B | A missed | B missed |
|---:|---:|---|---|---:|---:|---:|---:|---|---|
| 0.03 | 2 | 7 (7,7,8,7,8) | 6 (6,6,6,6,6) | +50% | +72% | 75.2% | 76.1% | edge,reset,wordmi,near,drift,MF,Rlast | edge,R,reset,near,types,MF |
| 0.03 | 5 | 7 (7,7,7,7,6) | 6 (6,6,6,6,6) | +21% | +37% | 74.7% | 76.0% | edge,reset,wordmi,oneedit,drift,MF,Rlast | edge,R,reset,near,types,MF |
| 0.03 | 10 | 7 (7,7,7,7,7) | 6 (6,6,6,6,6) | +7% | +19% | 75.5% | 76.4% | edge,reset,wordmi,near,drift,MF,Rlast | edge,R,reset,near,types,MF |
| 0.06 | 2 | 8 (8,8,8,8,8) | 6 (6,6,6,6,6) | +106% | +145% | 78.6% | 78.4% | edge,reset,wordmi,near,drift,types,MF,Rlast | edge,R,reset,near,types,MF |
| 0.06 | 5 | 8 (8,8,8,8,7) | 6 (6,6,6,6,7) | +52% | +81% | 77.8% | 78.3% | edge,reset,wordmi,near,drift,types,MF,Rlast | edge,R,reset,near,types,MF |
| 0.06 | 10 | 7 (7,7,7,7,7) | 6 (6,5,6,6,6) | +21% | +39% | 78.4% | 78.7% | edge,reset,wordmi,drift,types,MF,Rlast | edge,R,reset,near,types,MF |
| 0.1 | 2 | 8 (8,8,8,8,8) | 6 (7,6,6,6,5) | +171% | +233% | 80.9% | 81.0% | edge,reset,wordmi,near,drift,types,MF,Rlast | edge,R,reset,near,types,MF |
| 0.1 | 5 | 8 (8,8,8,8,8) | 6 (6,6,6,6,6) | +92% | +132% | 80.1% | 81.7% | edge,reset,wordmi,near,drift,types,MF,Rlast | edge,R,reset,near,types,MF |
| 0.1 | 10 | 8 (8,8,8,8,8) | 6 (6,7,6,6,6) | +38% | +65% | 81.1% | 81.5% | edge,reset,wordmi,near,drift,types,MF,Rlast | edge,R,reset,near,types,MF |
