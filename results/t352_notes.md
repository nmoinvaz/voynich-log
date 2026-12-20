## T352: letter-pair and shifted-table controls (Rust solver)

| Control | Settings | Letters right |
|---|---|---:|
| word2 Latin | 4M x 2 / 4M x 8 / 16M x 2 / 16M x 8 / 64M x 2 | .089 / .101 / .078 / .070 / .083 |
| core2 Italian | 4M x 8 / 16M x 2 / 16M x 8 / 64M x 2 | .076 / .076 / .091 / .070 |
| rest2, core2 Latin | 4M x 2 | .069, .090 |
| ak_rest Latin, shift rate .0005 / .01 / .05 / .2 | 4M x 4 | .054 / .137 / .072 / .079 |
| ak_word Italian, same rates | 4M x 4 | .089 / .117 / .079 / .053 |
| order 4 / 5 (2 restarts) | word2 Latin | .069 / .098 |
| | core2 Italian | .078 / .119 |
| | ak_rest Latin | .122 / .097 |
| | word German (passes at order 3: .94) | .153 / .168 |
| order 3 via the new path | rest Latin | .971, gain +0.4392 (identical to before) |
