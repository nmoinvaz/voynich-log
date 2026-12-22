# T993: replay of T667 (F758)

**Supported.** Every number compared in `results/t667/README.md` and in
findings row F758 reproduces, and the verdict is again "between". The replayed
`tables.md` and `t667.svg` are byte-identical to T667's.

The whole scope in [plan.md](plan.md) ran, with no subset. Old scripts were run
unchanged, with their own seeds, on Python 3.14.7 and NumPy 2.5.5.

## Commands

Run from the worktree root with `gtimeout 1800 sh scripts/t993_run.sh`, which
exited 0. In the table, `PY` is
`nice -n 10 uv run -q --no-project --with numpy python -I -B` and `ARGS` is
`~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl`.

| Command | Exit | Result |
|---|---:|---|
| `PY scripts/t667_length.py ARGS > t667/tables.md` | 0 | all controls passed |
| `diff results/t667/tables.md t667/tables.md` | 0 | identical |
| `PY scripts/t993_t667_graph.py > t667/graph.md` | 0 | drew `t667/t667.svg` |
| `diff results/t667/t667.svg t667/t667.svg` | 0 | identical |
| `PY scripts/t667_length.py ARGS --controls` | 0 | stopped before measurement |
| same with `--mutate=variance` | 1 | exact null SD mismatch |
| same with `--mutate=limit` | 1 | calibration boundaries failed |
| same with `--mutate=edge` | 1 | word contrast fixture failed |
| same with `--mutate=split` | 1 | outgoing split fixture failed |
| same with `--mutate=page` | 1 | bootstrap page fixture failed |
| same with `--mutate=plant` | 1 | planted shortening fixture failed |
| same with `--mutate=list` | 1 | T652 panel changed |
| `PY scripts/t993_compare.py` | 0 | 240 compared, 0 differ |

The `t667/` paths are under `results/t993/`. Exit 1 is the expected result for
each mutation.

## Differences from the old text

None in any number. The old README runs the script with another local Python
environment; this replay used `uv`. `scripts/t993_t667_graph.py` differs from
`t667_graph.py` in one line, the root folder, so that T667's figure is not
overwritten.

F758 says manuscript means are "mostly +.06 to +.34". The replay has 17 of 21
in that range after rounding to two places.

## Compared numbers

| Source | Item | Logged | Replayed | Match |
|---|---|---:|---:|---|
| README main | F1 Pages | 66 | 66 | yes |
| README main | F1 Lines | 4122 | 4122 | yes |
| README main | F1 Mean | +0.069415 | +0.069415 | yes |
| README main | F1 Low | +0.036860 | +0.036860 | yes |
| README main | F1 High | +0.102636 | +0.102636 | yes |
| README main | F1 Null-SD | 0.0176957 | 0.0176957 | yes |
| README main | F1 Mean/null-SD | +3.9227 | +3.9227 | yes |
| README main | B2 Pages | 10 | 10 | yes |
| README main | B2 Lines | 637 | 637 | yes |
| README main | B2 Mean | +0.060768 | +0.060768 | yes |
| README main | B2 Low | -0.036768 | -0.036768 | yes |
| README main | B2 High | +0.160831 | +0.160831 | yes |
| README main | B2 Null-SD | 0.0443897 | 0.0443897 | yes |
| README main | B2 Mean/null-SD | +1.3690 | +1.3690 | yes |
| README main | B3 Pages | 17 | 17 | yes |
| README main | B3 Lines | 1048 | 1048 | yes |
| README main | B3 Mean | +0.062364 | +0.062364 | yes |
| README main | B3 Low | -0.014707 | -0.014707 | yes |
| README main | B3 High | +0.129982 | +0.129982 | yes |
| README main | B3 Null-SD | 0.0352269 | 0.0352269 | yes |
| README main | B3 Mean/null-SD | +1.7704 | +1.7704 | yes |
| README main | V06 Pages | 56 | 56 | yes |
| README main | V06 Lines | 1016 | 1016 | yes |
| README main | V06 Mean | +0.161007 | +0.161007 | yes |
| README main | V06 Low | +0.101668 | +0.101668 | yes |
| README main | V06 High | +0.218947 | +0.218947 | yes |
| README main | V06 Null-SD | 0.0356802 | 0.0356802 | yes |
| README main | V06 Mean/null-SD | +4.5125 | +4.5125 | yes |
| README main | VA Pages | 30 | 30 | yes |
| README main | VA Lines | 1069 | 1069 | yes |
| README main | VA Mean | +0.287951 | +0.287951 | yes |
| README main | VA Low | +0.215814 | +0.215814 | yes |
| README main | VA High | +0.357353 | +0.357353 | yes |
| README main | VA Null-SD | 0.0327271 | 0.0327271 | yes |
| README main | VA Mean/null-SD | +8.7985 | +8.7985 | yes |
| README main | VC Pages | 57 | 57 | yes |
| README main | VC Lines | 856 | 856 | yes |
| README main | VC Mean | +0.022563 | +0.022563 | yes |
| README main | VC Low | -0.104538 | -0.104538 | yes |
| README main | VC High | +0.123952 | +0.123952 | yes |
| README main | VC Null-SD | 0.0377073 | 0.0377073 | yes |
| README main | VC Mean/null-SD | +0.5984 | +0.5984 | yes |
| README main | D1 Pages | 21 | 21 | yes |
| README main | D1 Lines | 1386 | 1386 | yes |
| README main | D1 Mean | +0.184496 | +0.184496 | yes |
| README main | D1 Low | +0.131045 | +0.131045 | yes |
| README main | D1 High | +0.229847 | +0.229847 | yes |
| README main | D1 Null-SD | 0.0309018 | 0.0309018 | yes |
| README main | D1 Mean/null-SD | +5.9704 | +5.9704 | yes |
| README main | D2 Pages | 27 | 27 | yes |
| README main | D2 Lines | 1114 | 1114 | yes |
| README main | D2 Mean | +0.135159 | +0.135159 | yes |
| README main | D2 Low | +0.068548 | +0.068548 | yes |
| README main | D2 High | +0.202131 | +0.202131 | yes |
| README main | D2 Null-SD | 0.0360316 | 0.0360316 | yes |
| README main | D2 Mean/null-SD | +3.7511 | +3.7511 | yes |
| README main | D3 Pages | 36 | 36 | yes |
| README main | D3 Lines | 1446 | 1446 | yes |
| README main | D3 Mean | +0.017244 | +0.017244 | yes |
| README main | D3 Low | -0.055127 | -0.055127 | yes |
| README main | D3 High | +0.091363 | +0.091363 | yes |
| README main | D3 Null-SD | 0.0324266 | 0.0324266 | yes |
| README main | D3 Mean/null-SD | +0.5318 | +0.5318 | yes |
| README main | D4 Pages | 26 | 26 | yes |
| README main | D4 Lines | 655 | 655 | yes |
| README main | D4 Mean | -0.134654 | -0.134654 | yes |
| README main | D4 Low | -0.215992 | -0.215992 | yes |
| README main | D4 High | -0.053068 | -0.053068 | yes |
| README main | D4 Null-SD | 0.0490216 | 0.0490216 | yes |
| README main | D4 Mean/null-SD | -2.7468 | -2.7468 | yes |
| README main | P1 Pages | 20 | 20 | yes |
| README main | P1 Lines | 474 | 474 | yes |
| README main | P1 Mean | +0.368380 | +0.368380 | yes |
| README main | P1 Low | +0.301813 | +0.301813 | yes |
| README main | P1 High | +0.442691 | +0.442691 | yes |
| README main | P1 Null-SD | 0.0505254 | 0.0505254 | yes |
| README main | P1 Mean/null-SD | +7.2910 | +7.2910 | yes |
| README main | H1 Pages | 121 | 121 | yes |
| README main | H1 Lines | 8254 | 8254 | yes |
| README main | H1 Mean | +0.172006 | +0.172006 | yes |
| README main | H1 Low | +0.147325 | +0.147325 | yes |
| README main | H1 High | +0.194983 | +0.194983 | yes |
| README main | H1 Null-SD | 0.0125853 | 0.0125853 | yes |
| README main | H1 Mean/null-SD | +13.6673 | +13.6673 | yes |
| README main | H2 Pages | 62 | 62 | yes |
| README main | H2 Lines | 865 | 865 | yes |
| README main | H2 Mean | +0.173835 | +0.173835 | yes |
| README main | H2 Low | +0.102168 | +0.102168 | yes |
| README main | H2 High | +0.248876 | +0.248876 | yes |
| README main | H2 Null-SD | 0.0390106 | 0.0390106 | yes |
| README main | H2 Mean/null-SD | +4.4561 | +4.4561 | yes |
| README main | H3 Pages | 122 | 122 | yes |
| README main | H3 Lines | 1995 | 1995 | yes |
| README main | H3 Mean | +0.206032 | +0.206032 | yes |
| README main | H3 Low | +0.160493 | +0.160493 | yes |
| README main | H3 High | +0.253391 | +0.253391 | yes |
| README main | H3 Null-SD | 0.0251272 | 0.0251272 | yes |
| README main | H3 Mean/null-SD | +8.1996 | +8.1996 | yes |
| README main | H4 Pages | 117 | 117 | yes |
| README main | H4 Lines | 3645 | 3645 | yes |
| README main | H4 Mean | +0.184913 | +0.184913 | yes |
| README main | H4 Low | +0.141997 | +0.141997 | yes |
| README main | H4 High | +0.230341 | +0.230341 | yes |
| README main | H4 Null-SD | 0.0203740 | 0.0203740 | yes |
| README main | H4 Mean/null-SD | +9.0759 | +9.0759 | yes |
| README main | H5 Pages | 82 | 82 | yes |
| README main | H5 Lines | 3788 | 3788 | yes |
| README main | H5 Mean | +0.191687 | +0.191687 | yes |
| README main | H5 Low | +0.149201 | +0.149201 | yes |
| README main | H5 High | +0.235033 | +0.235033 | yes |
| README main | H5 Null-SD | 0.0196466 | 0.0196466 | yes |
| README main | H5 Mean/null-SD | +9.7567 | +9.7567 | yes |
| README main | H7 Pages | 451 | 451 | yes |
| README main | H7 Lines | 7035 | 7035 | yes |
| README main | H7 Mean | +0.236389 | +0.236389 | yes |
| README main | H7 Low | +0.207371 | +0.207371 | yes |
| README main | H7 High | +0.268637 | +0.268637 | yes |
| README main | H7 Null-SD | 0.0137604 | 0.0137604 | yes |
| README main | H7 Mean/null-SD | +17.1790 | +17.1790 | yes |
| README main | H9 Pages | 88 | 88 | yes |
| README main | H9 Lines | 1083 | 1083 | yes |
| README main | H9 Mean | +0.235365 | +0.235365 | yes |
| README main | H9 Low | +0.175680 | +0.175680 | yes |
| README main | H9 High | +0.296749 | +0.296749 | yes |
| README main | H9 Null-SD | 0.0348581 | 0.0348581 | yes |
| README main | H9 Mean/null-SD | +6.7521 | +6.7521 | yes |
| README main | H11 Pages | 106 | 106 | yes |
| README main | H11 Lines | 4141 | 4141 | yes |
| README main | H11 Mean | +0.339561 | +0.339561 | yes |
| README main | H11 Low | +0.297761 | +0.297761 | yes |
| README main | H11 High | +0.383257 | +0.383257 | yes |
| README main | H11 Null-SD | 0.0175523 | 0.0175523 | yes |
| README main | H11 Mean/null-SD | +19.3457 | +19.3457 | yes |
| README main | H12 Pages | 444 | 444 | yes |
| README main | H12 Lines | 7299 | 7299 | yes |
| README main | H12 Mean | +0.211433 | +0.211433 | yes |
| README main | H12 Low | +0.185948 | +0.185948 | yes |
| README main | H12 High | +0.239778 | +0.239778 | yes |
| README main | H12 Null-SD | 0.0133275 | 0.0133275 | yes |
| README main | H12 Mean/null-SD | +15.8644 | +15.8644 | yes |
| README main | H13 Pages | 184 | 184 | yes |
| README main | H13 Lines | 7238 | 7238 | yes |
| README main | H13 Mean | +0.223807 | +0.223807 | yes |
| README main | H13 Low | +0.197704 | +0.197704 | yes |
| README main | H13 High | +0.250829 | +0.250829 | yes |
| README main | H13 Null-SD | 0.0139479 | 0.0139479 | yes |
| README main | H13 Mean/null-SD | +16.0459 | +16.0459 | yes |
| README main | ZL3b-A Pages | 114 | 114 | yes |
| README main | ZL3b-A Lines | 829 | 829 | yes |
| README main | ZL3b-A Mean | +0.011193 | +0.011193 | yes |
| README main | ZL3b-A Low | -0.064865 | -0.064865 | yes |
| README main | ZL3b-A High | +0.086549 | +0.086549 | yes |
| README main | ZL3b-A Null-SD | 0.0362458 | 0.0362458 | yes |
| README main | ZL3b-A Mean/null-SD | +0.3088 | +0.3088 | yes |
| README main | ZL3b-B Pages | 82 | 82 | yes |
| README main | ZL3b-B Lines | 1432 | 1432 | yes |
| README main | ZL3b-B Mean | -0.244974 | -0.244974 | yes |
| README main | ZL3b-B Low | -0.301717 | -0.301717 | yes |
| README main | ZL3b-B High | -0.188187 | -0.188187 | yes |
| README main | ZL3b-B Null-SD | 0.0269679 | 0.0269679 | yes |
| README main | ZL3b-B Mean/null-SD | -9.0839 | -9.0839 | yes |
| README main | IT2a-A Pages | 114 | 114 | yes |
| README main | IT2a-A Lines | 820 | 820 | yes |
| README main | IT2a-A Mean | -0.041180 | -0.041180 | yes |
| README main | IT2a-A Low | -0.120594 | -0.120594 | yes |
| README main | IT2a-A High | +0.044942 | +0.044942 | yes |
| README main | IT2a-A Null-SD | 0.0368130 | 0.0368130 | yes |
| README main | IT2a-A Mean/null-SD | -1.1186 | -1.1186 | yes |
| README main | IT2a-B Pages | 82 | 82 | yes |
| README main | IT2a-B Lines | 1440 | 1440 | yes |
| README main | IT2a-B Mean | -0.351965 | -0.351965 | yes |
| README main | IT2a-B Low | -0.412750 | -0.412750 | yes |
| README main | IT2a-B High | -0.288756 | -0.288756 | yes |
| README main | IT2a-B Null-SD | 0.0269024 | 0.0269024 | yes |
| README main | IT2a-B Mean/null-SD | -13.0830 | -13.0830 | yes |
| README main | GC2a-A Pages | 114 | 114 | yes |
| README main | GC2a-A Lines | 780 | 780 | yes |
| README main | GC2a-A Mean | +0.098805 | +0.098805 | yes |
| README main | GC2a-A Low | +0.012565 | +0.012565 | yes |
| README main | GC2a-A High | +0.187007 | +0.187007 | yes |
| README main | GC2a-A Null-SD | 0.0376917 | 0.0376917 | yes |
| README main | GC2a-A Mean/null-SD | +2.6214 | +2.6214 | yes |
| README main | GC2a-B Pages | 82 | 82 | yes |
| README main | GC2a-B Lines | 1377 | 1377 | yes |
| README main | GC2a-B Mean | -0.268314 | -0.268314 | yes |
| README main | GC2a-B Low | -0.318325 | -0.318325 | yes |
| README main | GC2a-B High | -0.217567 | -0.217567 | yes |
| README main | GC2a-B Null-SD | 0.0273067 | 0.0273067 | yes |
| README main | GC2a-B Mean/null-SD | -9.8259 | -9.8259 | yes |
| README secondary | ZL3b-A Main | +0.01119 | +0.01119 | yes |
| README secondary | ZL3b-A No-m | +0.02109 | +0.02109 | yes |
| README secondary | ZL3b-A Final | +0.46484 | +0.46484 | yes |
| README secondary | ZL3b-A First | +0.18145 | +0.18145 | yes |
| README secondary | ZL3b-B Main | −0.24497 | -0.24497 | yes |
| README secondary | ZL3b-B No-m | −0.24715 | -0.24715 | yes |
| README secondary | ZL3b-B Final | +0.26525 | +0.26525 | yes |
| README secondary | ZL3b-B First | +0.14769 | +0.14769 | yes |
| README secondary | IT2a-A Main | −0.04118 | -0.04118 | yes |
| README secondary | IT2a-A No-m | −0.04303 | -0.04303 | yes |
| README secondary | IT2a-A Final | +0.46909 | +0.46909 | yes |
| README secondary | IT2a-A First | +0.18456 | +0.18456 | yes |
| README secondary | IT2a-B Main | −0.35196 | -0.35196 | yes |
| README secondary | IT2a-B No-m | −0.35381 | -0.35381 | yes |
| README secondary | IT2a-B Final | +0.15595 | +0.15595 | yes |
| README secondary | IT2a-B First | +0.15818 | +0.15818 | yes |
| README secondary | GC2a-A Main | +0.09881 | +0.09881 | yes |
| README secondary | GC2a-A No-m | +0.07900 | +0.07900 | yes |
| README secondary | GC2a-A Final | +0.52174 | +0.52174 | yes |
| README secondary | GC2a-A First | +0.16456 | +0.16456 | yes |
| README secondary | GC2a-B Main | −0.26831 | -0.26831 | yes |
| README secondary | GC2a-B No-m | −0.25802 | -0.25802 | yes |
| README secondary | GC2a-B Final | +0.16639 | +0.16639 | yes |
| README secondary | GC2a-B First | +0.16169 | +0.16169 | yes |
| README control | Mean across 5,400 standardized shuffles | +0.007040 | +0.007040 | yes |
| README control | Pooled variance | 0.990791 | 0.990791 | yes |
| README control | Largest absolute text mean in standard errors | 2.07174 | 2.07174 | yes |
| README control | plants in nine texts | 20 / 20 | 20 / 20 in 9 | yes |
| README control | standardized shuffles | 5,400 | 5400 | yes |
| F758 | ZL B D | -.245 | -.245 | yes |
| F758 | IT2a B D | -.352 | -.352 | yes |
| F758 | GC2a B D | -.268 | -.268 | yes |
| F758 | ZL A D | +.011 | +.011 | yes |
| F758 | 20 of 21 low | +.02 | +.02 | yes |
| F758 | 20 of 21 high | +.37 | +.37 | yes |
| F758 | lowest manuscript | D4 | D4 | yes |
| F758 | D4 D | -.135 | -.135 | yes |
| F758 | ZL B lines | 1,432 | 1,432 | yes |
| F758 | ZL B low | -.302 | -.302 | yes |
| F758 | ZL B high | -.188 | -.188 | yes |
| F758 | D4 low | -.216 | -.216 | yes |
| F758 | D4 high | -.053 | -.053 | yes |
| F758 | ZL B null SD | .027 | .027 | yes |
| F758 | ZL B z | -9.1 | -9.1 | yes |
| F758 | ZL B first word | +.15 | +.15 | yes |
| F758 | ZL B paragraph-final | +.27 | +.27 | yes |
| F758 | manuscript means mostly +.06 to +.34 | mostly | 17 of 21 | yes |
| rule | ZL A inside manuscript range | yes | yes | yes |
| rule | ZL B below all manuscripts | yes | yes | yes |
| rule | ZL B interval overlaps D4 | yes | yes | yes |
| rule | verdict word | Between | Between | yes |
