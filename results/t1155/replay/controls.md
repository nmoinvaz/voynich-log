## T550 controls

Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.

1. s 2, f .08 against T535 B seed 610: lines byte-identical, layout byte-identical.
2. Reader on that text: 99.30% (pass).
3. Hidden setting: a text at s 3, f 0.15, seed 521 (reader 99.58%), fitted as if it were the manuscript. The rule picks s 2.5, f 0.15 (FAIL).

| s | f | Reader, lowest | Misses | Types per 10k | Singletons | Split | Edge excess | Vocabulary held | Distance | Gates | Chosen |
|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---|---|
| 2 | 0.06 | 99.50% | 2 | 3,041 | 63.9% | 22.8% | +0.241 | types, split | 0.464 | pass |  |
| 2 | 0.1 | 99.45% | 0 | 3,372 | 68.6% | 24.8% | +0.244 | types, singletons, split | 0.237 | pass |  |
| 2 | 0.15 | 99.44% | 0 | 3,785 | 72.8% | 25.4% | +0.238 | types, singletons, split | 0.123 | pass |  |
| 2 | 0.2 | 99.40% | 1 | 4,213 | 76.4% | 25.1% | +0.238 | types, singletons, split | 0.263 | pass |  |
| 2.5 | 0.06 | 99.48% | 1 | 3,076 | 63.7% | 22.8% | +0.233 | types, split | 0.456 | pass |  |
| 2.5 | 0.1 | 99.44% | 0 | 3,342 | 68.5% | 26.5% | +0.244 | types, singletons, split | 0.183 | pass |  |
| 2.5 | 0.15 | 99.39% | 0 | 3,737 | 73.1% | 27.0% | +0.247 | types, singletons, split | 0.046 | pass | yes |
| 2.5 | 0.2 | 99.41% | 0 | 4,159 | 76.3% | 25.7% | +0.243 | types, singletons, split | 0.226 | pass |  |
| 3 | 0.06 | 99.46% | 1 | 3,001 | 63.7% | 23.6% | +0.246 | types, split | 0.449 | pass |  |
| 3 | 0.1 | 99.45% | 0 | 3,403 | 68.4% | 25.5% | +0.244 | types, singletons, split | 0.205 | pass |  |
| 3 | 0.15 | 99.39% | 0 | 3,761 | 72.7% | 26.5% | +0.240 | types, singletons, split | 0.077 | pass |  |
| 3 | 0.2 | 99.41% | 0 | 4,195 | 76.5% | 25.6% | +0.249 | types, singletons, split | 0.241 | pass |  |
| 3.5 | 0.06 | 99.46% | 1 | 3,001 | 63.7% | 23.6% | +0.246 | types, split | 0.449 | pass |  |
| 3.5 | 0.1 | 99.45% | 0 | 3,403 | 68.4% | 25.5% | +0.244 | types, singletons, split | 0.205 | pass |  |
| 3.5 | 0.15 | 99.39% | 0 | 3,761 | 72.7% | 26.5% | +0.240 | types, singletons, split | 0.077 | pass |  |
| 3.5 | 0.2 | 99.41% | 0 | 4,195 | 76.5% | 25.6% | +0.249 | types, singletons, split | 0.241 | pass |  |
