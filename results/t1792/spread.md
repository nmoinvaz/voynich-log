# T1792 gate under hash seeds 0 to 4

| seed | sha256 of gate.json | gate.txt same as seed 0 | gate passed |
|---:|---|---|---|
| 0 | `ee5ad45a27ae8698` | yes | no |
| 1 | `a7343e5cfd80ed21` | yes | no |
| 2 | `d0cd46116a5e52c8` | yes | no |
| 3 | `478bfde878beb2cc` | yes | no |
| 4 | `3d83306829a1b7de` | yes | no |

Values that differ between seeds: 242. Outside `sc:drift`: 0.

| section | drift values | texts | largest rho max - min | texts where p differs | largest p max - min | texts where the drift verdict (rho >= .1, p < .01) flips |
|---|---|---:|---:|---:|---:|---:|
| B | rho, p | 103 | 0.00036 | 10 | 0.0100 | 0 |
| A | rho, p | 98 | 0.00062 | 25 | 0.0149 | 0 |
