## T461 controls

Table chart (class of last glyph -> table): y -> gamma1, n -> beta3, l -> beta3, r -> beta3, other -> gamma2

### 1. Decryption with the key (share of plaintext letters recovered)

| Setting | Latin A | Latin B | Italian A | Italian B |
|---|---:|---:|---:|---:|
| q000 | 100.00% | 100.00% | 100.00% | 100.00% |
| tab_q050_carry | 100.00% | 100.00% | 100.00% | 100.00% |
| tab_q050_fresh | 100.00% | 100.00% | 100.00% | 100.00% |
| tab_q080_carry | 100.00% | 100.00% | 100.00% | 100.00% |
| tab_q080_fresh | 100.00% | 100.00% | 100.00% | 100.00% |
| tab_q100_carry | 100.00% | 100.00% | 100.00% | 100.00% |
| tab_q100_fresh | 100.00% | 100.00% | 100.00% | 100.00% |
| hom_q050_carry | 100.00% | 100.00% | 100.00% | 100.00% |
| hom_q050_fresh | 100.00% | 100.00% | 100.00% | 100.00% |
| hom_q080_carry | 100.00% | 100.00% | 100.00% | 100.00% |
| hom_q080_fresh | 100.00% | 100.00% | 100.00% | 100.00% |
| hom_q100_carry | 100.00% | 100.00% | 100.00% | 100.00% |
| hom_q100_fresh | 100.00% | 100.00% | 100.00% | 100.00% |

### 2. q = 0 against the archive ciphertext at the same token count

| Layout | Text | Tokens | Edge MI excess | Edge MI raw | Singletons |
|---|---|---:|---:|---:|---:|
| A | archive (Pliny) | 11,194 | +0.0041 | 0.0195 | 58.9% |
| A | q = 0 (Latin Bible) | 11,194 | +0.0041 | 0.0185 | 57.2% |
| A | difference (pass) | | +0.0000 | | -1.7 points |
| B | archive (Pliny) | 22,996 | +0.0039 | 0.0111 | 47.5% |
| B | q = 0 (Latin Bible) | 22,996 | +0.0022 | 0.0095 | 46.1% |
| B | difference (pass) | | -0.0017 | | -1.4 points |

Controls pass: True
