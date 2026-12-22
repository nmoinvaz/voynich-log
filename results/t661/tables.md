# T661 · Opening runs with pair counts fixed

## Synthetic outgoing-list check

Length, orders, maximum absolute z, repeat fraction, attainable (triples, quadruples)

```
9 2 1.140 0.4951 [(3, 1), (4, 2)]
9 2 1.260 0.4919 [(2, 0)]
9 3 1.351 0.3319 [(0, 0), (1, 0), (2, 1)]
```

## Two independent streams of 5,000 draws

| Reading | Paragraphs | Variable-order | Variable-triples | Rejection-sampled | Exact-mean | Exact-SD | Mean1 | Mean2 | Corr1 | Corr2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ZL3b | 712 | 147 | 45 | 15 | 101.7772 | 3.5346 | 101.7424 | 101.7824 | +0.0032 | +0.0075 |
| IT2a | 746 | 143 | 43 | 15 | 99.6131 | 3.4501 | 99.6892 | 99.6682 | +0.0168 | -0.0089 |
| GC2a | 750 | 141 | 41 | 13 | 98.6379 | 3.3890 | 98.6502 | 98.6376 | +0.0051 | -0.0020 |

## Controls out of 20

| Reading | Minimum | Maximum | Goal | Planted | Excess | SDs | Hits | False | Plant-p | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ZL3b | 72 | 131 | 128 | 128 | 26.223 | 7.419 | 20 | 0 | 9.999e-05 | pass |
| IT2a | 70 | 127 | 126 | 126 | 26.387 | 7.648 | 20 | 0 | 9.999e-05 | pass |
| GC2a | 70 | 124 | 125 | 124 | 25.362 | 7.484 | 20 | 0 | 9.999e-05 | pass |

## Run counts

| Reading | Triples | Expected | p | Exact-p | Quadruples | Expected | p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ZL3b | 101 | 101.7624 | 0.633837 | 0.641259 | 8 | 6.9950 | 0.342966 |
| IT2a | 100 | 99.6787 | 0.517248 | 0.513329 | 8 | 6.3857 | 0.168383 |
| GC2a | 98 | 98.6439 | 0.633837 | 0.631934 | 8 | 6.6944 | 0.249675 |

Pairs only.
