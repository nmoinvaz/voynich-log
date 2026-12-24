# T1789 gate

| model | section | seed | words | sha256 | differs from T1774 |
|---|---|---:|---:|---|---|
| T213 | A | 7 | 11,194 | 69c8c04526432b58 | nothing |
| T213 | B | 7 | 22,996 | 5ef3e074ee92ad73 | nothing |
| T333 | A | 7 | 11,194 | 8939bde1e8eb2142 | nothing |
| T333 | B | 7 | 22,996 | ce6e6518d55f8446 | nothing |
| T335 | A | 7 | 11,194 | 832654cf5dfd3a8d | nothing |
| T335 | B | 7 | 22,996 | ba9bed17c8ad532b | nothing |
| T466 | A | 461 | 11,194 | e64df43490b31e30 | nothing |
| T466 | B | 461 | 22,996 | 01cd4ec08d4e85df | nothing |
| T467 | A | 455 | 11,194 | 0d2c49848a78f3a4 | nothing |
| T467 | B | 455 | 22,996 | 6bc9e95c51e39298 | nothing |
| T486 | A | 455 | 11,194 | 8f5ceafa26b84147 | nothing |
| T486 | B | 455 | 22,996 | b5d14b5614c4ff71 | nothing |
| T530 | A | 590 | 11,194 | ed6ec7c2e1dd0132 | nothing |
| T530 | B | 590 | 22,996 | 37cbdd78fd539028 | nothing |
| T544 | A | 660 | 11,207 | b03fae794232465b | nothing |
| T544 | B | 660 | 23,023 | 692e2520d8dfc4fb | nothing |
| T546 | A | 680 | 11,229 | 9331e634b1f50d35 | nothing |
| T546 | B | 680 | 23,072 | 2081855a751357b9 | nothing |

## German plant, as printed

German 699678 tokens
| run | n | G | types removed |
|---|---:|---:|---:|
| 0 | 2 | 1.185 | 45.8% |
| 1 | 2 | 1.191 | 45.6% |
| 2 | 2 | 1.214 | 47.0% |
| 3 | 2 | 1.012 | 44.8% |
| 4 | 2 | 1.102 | 45.4% |
| 0 | 3 | 2.067 | 54.2% |
| 1 | 3 | 2.207 | 54.8% |
| 2 | 3 | 2.207 | 54.6% |
| 3 | 3 | 1.599 | 53.1% |
| 4 | 3 | 1.762 | 53.3% |

## Raw German, five runs

| run | tokens | link | G | removed |
|---:|---:|---:|---:|---:|
| 0 | 11,000 | 0.6608 | 0.661 | 26.5% |
| 1 | 11,000 | 0.5574 | 0.666 | 27.3% |
| 2 | 11,000 | 0.5582 | 0.664 | 28.6% |
| 3 | 11,000 | 0.7522 | 0.615 | 26.6% |
| 4 | 11,000 | 0.6955 | 0.629 | 26.6% |

| test | value | verdict |
|---|---|---|
| reproduction | 18 of 18 texts and check values equal | pass |
| forecast table | differs | FAIL |
| plant, 3 spellings, median | G 2.067, removed 54.2%; A matched True, B matched False | pass |
| raw German, median | G 0.661, removed 26.6%; A matched False, B matched False | pass |

Gate: FAILED.
