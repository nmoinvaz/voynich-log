# T652 · Blind screening

T632 tables and the complete T641 control report reproduced. Synthetic and split checks passed.

## Physical lines

Removed is the fraction of all alphabetic physical lines losing their initial token.
Marked includes explicit links and split marks. Guessed counts vocabulary exclusions.

| ID | Physical | First | Later | Marked | Guessed | Removed | Empty |
|---|---:|---:|---:|---:|---:|---:|---:|
| L1 | 414 | 15 | 398 | 0 | 113 | 27.29% | 1 |
| L2 | 609 | 16 | 592 | 0 | 265 | 43.51% | 1 |
| L3 | 430 | 8 | 422 | 0 | 111 | 25.81% | 0 |
| L4 | 598 | 19 | 578 | 0 | 153 | 25.59% | 1 |
| L5 | 418 | 12 | 406 | 0 | 104 | 24.88% | 0 |
| L6 | 460 | 16 | 443 | 2 | 217 | 47.61% | 1 |
| L7 | 432 | 10 | 422 | 0 | 132 | 30.56% | 0 |
| F1 | 5960 | 131 | 5820 | 0 | 1575 | 26.43% | 9 |
| F2 | 593 | 25 | 568 | 1 | 148 | 25.13% | 0 |
| B1 | 1000 | 31 | 969 | 51 | 267 | 31.80% | 0 |
| B2 | 1043 | 21 | 1018 | 282 | 88 | 35.47% | 4 |
| B3 | 1735 | 66 | 1669 | 9 | 597 | 34.93% | 0 |
| V02 | 598 | 16 | 581 | 130 | 0 | 21.74% | 1 |
| V06 | 1466 | 70 | 1394 | 320 | 0 | 21.83% | 2 |
| V17 | 731 | 31 | 700 | 221 | 0 | 30.23% | 0 |
| V19 | 602 | 16 | 586 | 143 | 0 | 23.75% | 0 |
| VA | 1189 | 32 | 1157 | 75 | 0 | 6.31% | 0 |
| VC | 1580 | 57 | 1516 | 623 | 0 | 39.43% | 7 |
| D1 | 1544 | 25 | 1519 | 119 | 0 | 7.71% | 0 |
| D2 | 1368 | 27 | 1341 | 154 | 0 | 11.26% | 0 |
| D3 | 2252 | 36 | 2216 | 576 | 0 | 25.58% | 0 |
| D4 | 1382 | 26 | 1356 | 261 | 0 | 18.89% | 0 |
| P1 | 1741 | 30 | 1622 | 0 | 433 | 24.87% | 89 |
| H1 | 11662 | 325 | 11301 | 1185 | 1502 | 23.04% | 36 |
| H2 | 1411 | 76 | 1327 | 245 | 106 | 24.88% | 8 |
| H3 | 2929 | 153 | 2759 | 241 | 356 | 20.38% | 17 |
| H4 | 6733 | 295 | 6427 | 1477 | 193 | 24.80% | 11 |
| H5 | 5788 | 190 | 5583 | 1109 | 256 | 23.58% | 15 |
| H6 | 25 | 2 | 23 | 2 | 1 | 12.00% | 0 |
| H7 | 9993 | 480 | 9502 | 1557 | 835 | 23.94% | 11 |
| H8 | 325 | 8 | 317 | 46 | 22 | 20.92% | 0 |
| H9 | 1672 | 92 | 1577 | 380 | 107 | 29.13% | 3 |
| H10 | 169 | 7 | 161 | 19 | 42 | 36.09% | 1 |
| H11 | 5466 | 250 | 5195 | 103 | 857 | 17.56% | 21 |
| H12 | 10107 | 613 | 9463 | 806 | 1224 | 20.09% | 31 |
| H13 | 11218 | 371 | 10794 | 2001 | 1038 | 27.09% | 53 |

## Power and admission

The z columns use the first integer crossing for each planted letter. Dashes mean no feasible pair.
Each control column counts hits in twenty runs. Admission requires power and length.

| ID | Later | Eligible | Low | z | High | z | False | Found | Power | Admit |
|---|---:|---:|---|---:|---|---:|---:|---:|---|---|
| L1 | 398 | 14 | — | — | — | — | 0 | 0 | no | no |
| L2 | 592 | 18 | s | -5.933 | e | +11.981 | 0 | 20 | yes | no |
| L3 | 422 | 14 | — | — | — | — | 0 | 0 | no | no |
| L4 | 578 | 20 | p | -5.059 | s | +11.409 | 0 | 20 | yes | no |
| L5 | 406 | 16 | — | — | — | — | 0 | 0 | no | no |
| L6 | 443 | 16 | — | — | — | — | 0 | 0 | no | no |
| L7 | 422 | 7 | — | — | — | — | 0 | 0 | no | no |
| F1 | 5820 | 21 | s | -16.801 | d | +37.034 | 0 | 20 | yes | yes |
| F2 | 568 | 11 | d | -5.995 | e | +12.655 | 0 | 20 | yes | no |
| B1 | 969 | 17 | e | -7.498 | l | +17.124 | 0 | 20 | yes | no |
| B2 | 1018 | 18 | d | -7.262 | e | +16.629 | 0 | 20 | yes | yes |
| B3 | 1669 | 20 | i | -9.435 | s | +20.274 | 0 | 20 | yes | yes |
| V02 | 581 | 16 | e | -5.656 | s | +11.797 | 0 | 20 | yes | no |
| V06 | 1394 | 18 | e | -8.868 | s | +19.426 | 0 | 20 | yes | yes |
| V17 | 700 | 16 | s | -6.036 | d | +14.033 | 0 | 20 | yes | no |
| V19 | 586 | 11 | p | -6.001 | e | +13.289 | 0 | 20 | yes | no |
| VA | 1157 | 19 | a | -7.209 | p | +16.245 | 0 | 20 | yes | yes |
| VC | 1516 | 19 | e | -8.252 | s | +18.784 | 0 | 20 | yes | yes |
| D1 | 1519 | 20 | d | -11.833 | v | +23.153 | 0 | 20 | yes | yes |
| D2 | 1341 | 16 | d | -10.416 | v | +21.752 | 0 | 20 | yes | yes |
| D3 | 2216 | 20 | d | -16.513 | s | +27.696 | 0 | 20 | yes | yes |
| D4 | 1356 | 13 | d | -11.920 | v | +21.239 | 0 | 20 | yes | yes |
| P1 | 1622 | 19 | c | -10.823 | p | +19.905 | 0 | 20 | yes | yes |
| H1 | 11301 | 27 | d | -31.761 | s | +56.317 | 0 | 20 | yes | yes |
| H2 | 1327 | 19 | d | -11.046 | s | +19.953 | 0 | 20 | yes | yes |
| H3 | 2759 | 19 | d | -14.233 | s | +28.135 | 0 | 20 | yes | yes |
| H4 | 6427 | 22 | d | -22.170 | e | +44.500 | 0 | 20 | yes | yes |
| H5 | 5583 | 22 | d | -20.413 | e | +40.640 | 0 | 20 | yes | yes |
| H6 | 23 | 0 | — | — | — | — | 0 | 0 | no | no |
| H7 | 9502 | 22 | d | -27.058 | e | +53.005 | 0 | 20 | yes | yes |
| H8 | 317 | 8 | — | — | — | — | 0 | 0 | no | no |
| H9 | 1577 | 18 | e | -10.357 | d | +23.544 | 0 | 20 | yes | yes |
| H10 | 161 | 0 | — | — | — | — | 0 | 0 | no | no |
| H11 | 5195 | 22 | d | -19.543 | s | +42.103 | 0 | 20 | yes | yes |
| H12 | 9463 | 23 | d | -26.210 | s | +56.239 | 0 | 20 | yes | yes |
| H13 | 10794 | 23 | d | -27.987 | e | +55.924 | 0 | 20 | yes | yes |

Admitted 21 of 36 manuscripts, including 5 Latin.

## Inventory only

Raw rows are TEI lines for short Berlin samples, all region lines for excluded Herne works,
and alphabetic lines for Paris pages without register IDs. None entered the power test.

| Source | Raw rows | Power |
|---|---:|---|
| Brussel, KBR, 2905-09 | 10346 | not tested |
| Brussel, KBR, 3093-95 | 6188 | not tested |
| Gent, UB, 1374 | 8431 | not tested |
| Paris · unresolved image IDs | 31377 | not tested |
| Philadelphia, Lewis E 199 | 1200 | not tested |
| SBB_PK_Hdschr25 | 234 | not tested |
| SBB_PK_Mgf19 | 550 | not tested |
| SBB_PK_Mgf76 | 454 | not tested |
| SBB_PK_Mgo511 | 54 | not tested |
| SBB_PK_Mgo6 | 95 | not tested |
| UBL_Ms687 | 382 | not tested |
| UBL_Ms758 | 547 | not tested |
| UBL_Ms762 | 111 | not tested |
| Wenen, ÖNB, 12.905 | 9095 | not tested |
| Wenen, ÖNB, 13.708 | 50076 | not tested |
