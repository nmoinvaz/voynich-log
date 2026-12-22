## T570 controls

Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.

Rule charts: k 6: y -> gamma2, n -> beta3, l -> beta2, r -> gamma1, other -> beta1; k 4: y -> beta3, n -> beta1, l -> alpha, r -> beta2, other -> beta3; k 3: y -> beta2, n -> alpha, l -> beta2, r -> beta1, other -> beta1.

1. Chart set to r2, against T535 B seed 610: lines byte-identical, layout byte-identical.
2. Reader on that text: 99.30% (pass).
3. Hidden setting: a text at k 3, seed 521 (reader 99.69%), fitted as if it were the manuscript. The rule picks k 3 (pass).

| k | Reader, lowest | Misses | Types per 10k | Types off | Singletons | Split | Eligible | Picked |
|---:|---:|---:|---:|---:|---:|---:|---|---|
| 4 | 99.49% | 1 | 2,939 | 11.1% | 63.9% | 33.0% | yes |  |
| 3 | 99.71% | 1 | 2,624 | 0.8% | 62.7% | 35.9% | yes | yes |
