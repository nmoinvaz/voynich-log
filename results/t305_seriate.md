## T305: rebuilding the writing order of the 23 herbal Currier A sheets (hand 1) from the words they share

Chance |rho| for 23 sheets in random order: 0.172. Recovery = |rho| between the rebuilt and the true writing order; neighbors = share of true writing neighbors that are neighbors in the rebuilt order; split-half R = |rho| between the orders rebuilt from odd and from even lines.

### Controls

| Distance | Method | Positive recovery | Positive neighbors | Positive split-half R | Negative split-half R (mean, max of 20) |
|---|---|---:|---:|---:|---:|
| d2 | path | 0.243 | 0.691 | 0.833 | 0.313, 0.774 |
| d2 | spectral | 0.223 | 0.191 | 0.815 | 0.687, 0.964 |
| cos | path | 0.999 | 0.973 | 0.680 | 0.190, 0.550 |
| cos | spectral | 0.416 | 0.318 | 0.476 | 0.192, 0.457 |

- Picked on the positive control: cos + path (mean recovery 0.999)
- Controls (positive recovery 0.999 >= .5, split-half R 0.680 >= .5; negative R 0.190 <= chance + .1 = 0.272): PASS

### Voynich

| Distance | Method | Split-half R | Negative runs at or above |
|---|---|---:|---:|
| d2 | path | 0.697 | 3/20 |
| d2 | spectral | 0.811 | 6/20 |
| cos | path | 0.230 | 9/20 |
| cos | spectral | 0.512 | 0/20 |

- Voynich split-half R 0.230 (cos + path), p 0.476 -> refuted

### Exploratory: the rebuilt order (full text, cos + path)

G4 (f52-f53) -> G3 (f51-f54) -> Q1 (f93-f96) -> O1 (f87-f90) -> A2 (f2-f7) -> D3 (f27-f30) -> G1 (f49-f56) -> B3 (f11-f14) -> B1 (f9-f16) -> F4 (f44-f45) -> C4 (f20-f21) -> D4 (f28-f29) -> B2 (f10-f15) -> E4 (f36-f37) -> C3 (f19-f22) -> B4 (f13-f13) -> C2 (f18-f23) -> C1 (f17-f24) -> A3 (f3-f6) -> E3 (f35-f38) -> F2 (f42-f47) -> A4 (f4-f5) -> D1 (f25-f32)

- vs binding order: |rho| 0.435, permutation p 0.0384
- Same-quire neighbors: 3/22, permutation p 0.3188
- Agreement of the other distance/method pairs with this order (|rho|): d2 + path 0.272, d2 + spectral 0.387, cos + spectral 0.374

### Exploratory: quires M and T, every path through the sheets ranked by length (1 = shortest)

| Quire | Distance | Paths | Shortest path (sheets) | Nesting order 1-2-...-n | Layfield-Davis table 14 | Layfield-Davis table 15 |
|---|---|---:|---|---:|---:|---:|
| M | d2 | 60 | 3-2-1-4-5 | 21 | 25 | 8 |
| M | cos | 60 | 1-4-2-5-3 | 36 | 13 | 12 |
| T | d2 | 360 | 1-6-5-4-2-3 | 51 | - | - |
| T | cos | 360 | 1-6-5-4-2-3 | 45 | - | - |
