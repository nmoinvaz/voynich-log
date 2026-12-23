# T1629: why the control failed (exploratory)

Currier B: 4,205 word types, 11 ch/sh twin pairs.

Planted tables with 5 or more twin pairs: 8 of 20. Passing the three checks with no twin floor: 20 of 20.

| Table | Distinct words in table | ch words | sh words | ch/sh twins in table | Twin pairs (30+ mid tokens) | Three checks |
|---:|---:|---:|---:|---:|---:|---|
| 0 | 4288 | 132 | 113 | 78 | 3 | yes |
| 1 | 4282 | 142 | 93 | 69 | 3 | yes |
| 2 | 4281 | 152 | 105 | 81 | 5 | yes |
| 3 | 4345 | 145 | 95 | 74 | 4 | yes |
| 4 | 4247 | 146 | 103 | 77 | 3 | yes |
| 5 | 4250 | 145 | 116 | 86 | 3 | yes |
| 6 | 4236 | 143 | 104 | 75 | 3 | yes |
| 7 | 4309 | 154 | 105 | 78 | 6 | yes |
| 8 | 4198 | 137 | 105 | 74 | 5 | yes |
| 9 | 4273 | 149 | 94 | 67 | 4 | yes |
| 10 | 4291 | 155 | 106 | 77 | 5 | yes |
| 11 | 4284 | 148 | 106 | 82 | 5 | yes |
| 12 | 4178 | 132 | 110 | 83 | 5 | yes |
| 13 | 4295 | 152 | 107 | 85 | 3 | yes |
| 14 | 4209 | 141 | 107 | 80 | 4 | yes |
| 15 | 4243 | 132 | 98 | 75 | 4 | yes |
| 16 | 4266 | 146 | 107 | 78 | 5 | yes |
| 17 | 4243 | 123 | 105 | 75 | 4 | yes |
| 18 | 4221 | 143 | 107 | 81 | 3 | yes |
| 19 | 4206 | 140 | 105 | 83 | 5 | yes |

## Before and after the plant (1600 rows)

Positions are not read here. Unplanted is the same draw before the `ch` cells move right.

Unplanted tables with 5 or more twin pairs: 10 of 20. Medians: 3,781.0 distinct words in the planted text, 78.0 ch/sh twins in the table, 4.0 twin pairs planted, 4.5 unplanted.

| Table | Distinct words in planted text | Twin pairs planted | Twin pairs unplanted |
|---:|---:|---:|---:|
| 0 | 3,796 | 3 | 3 |
| 1 | 3,796 | 3 | 5 |
| 2 | 3,835 | 5 | 5 |
| 3 | 3,849 | 4 | 5 |
| 4 | 3,773 | 3 | 3 |
| 5 | 3,776 | 3 | 5 |
| 6 | 3,753 | 3 | 4 |
| 7 | 3,831 | 6 | 3 |
| 8 | 3,778 | 5 | 4 |
| 9 | 3,784 | 4 | 5 |
| 10 | 3,831 | 5 | 5 |
| 11 | 3,808 | 5 | 5 |
| 12 | 3,724 | 5 | 5 |
| 13 | 3,844 | 3 | 3 |
| 14 | 3,735 | 4 | 4 |
| 15 | 3,758 | 4 | 3 |
| 16 | 3,786 | 5 | 5 |
| 17 | 3,762 | 4 | 3 |
| 18 | 3,753 | 3 | 4 |
| 19 | 3,735 | 5 | 5 |
