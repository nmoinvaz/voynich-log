## T566 controls

Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.

Charts: k 6: y -> gamma1, n -> alpha, l -> beta1, r -> beta1, other -> beta3; k 4: y -> alpha, n -> beta1, l -> beta1, r -> beta3, other -> beta1; k 3: y -> beta2, n -> alpha, l -> alpha, r -> alpha, other -> beta1.

1. Rebuilt chart at six tables equals r2. Against T535 B seed 610: lines byte-identical, layout byte-identical.
2. Reader on that text: 99.30% (pass).
3. Hidden setting: a text at k 3, seed 521 (reader 99.74%), fitted as if it were the manuscript. The rule picks k 3 (pass).

| k | Reader, lowest | Misses | Types per 10k | Types off | Singletons | Split | Eligible | Picked |
|---:|---:|---:|---:|---:|---:|---:|---|---|
| 4 | 99.47% | 2 | 2,745 | 8.9% | 63.8% | 35.5% | yes |  |
| 3 | 99.66% | 1 | 2,545 | 1.0% | 63.5% | 37.0% | yes | yes |
