## T1466 recount of T422d (own implementation)

### Controls (Latin in the ZL lines)

| Text | Pages O / R | init: O page / O later / R page / R later | init gap (CI) | init lambda (CI) | count: O page / O later / R page / R later | count gap (CI) | count lambda (CI) | Reading |
|---|---|---|---|---|---|---|---|---|
| Latin, none plant, pour 1 | 42 / 23 | 0.143 / 0.175 / 0.304 / 0.229 | -0.032 (-0.162 to +0.108) | -1.70 (-11.27 to 11.51) (not usable) | 1.238 / 1.301 / 1.478 / 1.931 | -0.063 (-0.420 to +0.301) | -10.02 (-52.76 to 49.02) (not usable) | none usable |
| Latin, none plant, pour 2 | 42 / 23 | 0.119 / 0.214 / 0.043 / 0.122 | -0.095 (-0.207 to +0.025) | 0.97 (-2.90 to 4.53) (not usable) | 1.714 / 1.563 / 1.957 / 1.729 | +0.151 (-0.324 to +0.619) | 1.10 (-5.79 to 9.38) (not usable) | none usable |
| Latin, entry plant, pour 1 | 42 / 23 | 0.429 / 0.175 / 0.652 / 0.550 | +0.254 (+0.075 to +0.428) | 1.48 (0.90 to 4.41) | 2.405 / 1.301 / 2.739 / 3.103 | +1.104 (+0.555 to +1.634) | 1.63 (1.07 to 3.17) | entry |
| Latin, entry plant, pour 2 | 42 / 23 | 0.500 / 0.214 / 0.391 / 0.473 | +0.286 (+0.105 to +0.464) | 0.91 (0.56 to 2.12) | 2.738 / 1.563 / 2.913 / 3.099 | +1.175 (+0.744 to +1.587) | 1.31 (0.91 to 2.05) | entry |
| Latin, page-only plant, pour 1 | 42 / 23 | 0.429 / 0.175 / 0.478 / 0.229 | +0.254 (+0.075 to +0.428) | 0.21 (-0.27 to 0.61) | 2.405 / 1.301 / 2.739 / 1.931 | +1.104 (+0.555 to +1.634) | 0.57 (0.31 to 1.10) | undecided |
| Latin, page-only plant, pour 2 | 42 / 23 | 0.500 / 0.214 / 0.522 / 0.122 | +0.286 (+0.105 to +0.464) | -0.32 (-1.33 to -0.02) | 2.738 / 1.563 / 3.304 / 1.729 | +1.175 (+0.744 to +1.587) | 0.14 (-0.11 to 0.38) | ordinary |

Readings out of 10: entry plant -> entry 10, none plant -> none usable 10, page-only plant -> ordinary 3, page-only plant -> undecided 7

Controls: FAIL

### Voynich

| Text | Pages O / R | init: O page / O later / R page / R later | init gap (CI) | init lambda (CI) | count: O page / O later / R page / R later | count gap (CI) | count lambda (CI) | Reading |
|---|---|---|---|---|---|---|---|---|
| Voynich ZL | 42 / 23 | 0.548 / 0.515 / 0.652 / 0.607 | +0.033 (-0.153 to +0.222) | 2.79 (-10.77 to 12.31) (not usable) | 2.071 / 1.223 / 1.609 / 1.534 | +0.848 (+0.357 to +1.323) | 0.37 (-0.05 to 0.90) | undecided |
| Voynich IT2a | 43 / 23 | 0.558 / 0.548 / 0.696 / 0.586 | +0.010 (-0.166 to +0.186) | 3.79 (-6.83 to 9.03) (not usable) | 2.233 / 1.298 / 1.739 / 1.506 | +0.934 (+0.412 to +1.459) | 0.22 (-0.27 to 0.65) | undecided |

Descriptive:

| Text | Length: O page / O later / R page / R later | Rest-of-line share |
|---|---|---|
| Voynich ZL | 43.0 / 41.4 / 52.6 / 53.7 | 0.055 / 0.032 / 0.035 / 0.032 |
| Voynich IT2a | 44.2 / 42.0 / 55.0 / 54.1 | 0.057 / 0.033 / 0.035 / 0.031 |

- Readings: ZL undecided, IT2a undecided.

### Resampling spread (20 seeds, 2000 draws each): mean and SD of each interval end

| Text | Measure | gap lo | gap hi | lambda lo | lambda hi |
|---|---|---|---|---|---|
| ZL | init | -0.146 ± 0.004 | 0.217 ± 0.005 | -12.030 ± 1.638 | 12.727 ± 1.604 |
| ZL | count | 0.348 ± 0.015 | 1.331 ± 0.018 | -0.079 ± 0.020 | 0.907 ± 0.029 |
| IT2a | init | -0.168 ± 0.005 | 0.187 ± 0.005 | -8.848 ± 1.990 | 9.982 ± 1.218 |
| IT2a | count | 0.386 ± 0.018 | 1.459 ± 0.016 | -0.291 ± 0.021 | 0.643 ± 0.013 |

### Resampling spread, no-plant pours 1 and 2 (20 seeds): mean ± SD of each interval end

| Pour | Measure | gap lo | gap hi | lambda lo | lambda hi |
|---|---|---|---|---|---|
| none 1 | init | -0.163 ± 0.004 | 0.109 ± 0.005 | -12.936 ± 1.947 | 12.101 ± 1.452 |
| none 1 | count | -0.407 ± 0.014 | 0.294 ± 0.009 | -52.827 ± 8.588 | 51.928 ± 5.675 |
| none 2 | init | -0.204 ± 0.003 | 0.024 ± 0.005 | -2.894 ± 0.672 | 5.700 ± 0.508 |
| none 2 | count | -0.301 ± 0.015 | 0.622 ± 0.014 | -8.800 ± 1.349 | 9.802 ± 1.322 |

### Planted-row cells: mean ± SD over 20 plant seeds (pours 1 and 2)

| Mode | Pour | init O page | init R page | init R later | count O page | count R page | count R later |
|---|---|---|---|---|---|---|---|
| entry | 1 | 0.494 ± 0.076 | 0.572 ± 0.115 | 0.543 ± 0.025 | 2.327 ± 0.165 | 2.883 ± 0.254 | 3.258 ± 0.083 |
| entry | 2 | 0.483 ± 0.067 | 0.422 ± 0.136 | 0.475 ± 0.027 | 2.767 ± 0.143 | 3.278 ± 0.287 | 3.074 ± 0.073 |
| page-only | 1 | 0.494 ± 0.076 | 0.552 ± 0.107 | 0.229 ± 0.000 | 2.327 ± 0.165 | 2.807 ± 0.183 | 1.931 ± 0.000 |
| page-only | 2 | 0.483 ± 0.067 | 0.385 ± 0.106 | 0.122 ± 0.000 | 2.767 ± 0.143 | 3.237 ± 0.195 | 1.729 ± 0.000 |

### All pours (reading per pour)

| Mode | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| none | none usable | none usable | none usable | none usable | none usable | none usable | none usable | none usable | none usable | none usable |
| entry | entry | entry | entry | entry | entry | entry | entry | entry | entry | entry |
| page-only | undecided | ordinary | ordinary | undecided | undecided | undecided | undecided | undecided | ordinary | undecided |
