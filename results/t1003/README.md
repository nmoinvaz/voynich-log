# T1003: does an independent recount reproduce T974's curvature? (#606)

**Supported.** Tokens, types and every C reproduce under T974's conventions: 56 of 56 checks.
The recount does not reproduce them from the written plan alone. Under the choices fixed before
reading the code, only the 4 "French is the natural minimum" checks pass, 4 of 56.

This confirms T974's arithmetic, not its verdict: bands, gates and plants were not rerun, and the
other natural texts were not recounted.

## Recount
| cell | tokens | types | C manuscript | C French | C Dutch | C H1 |
|---|---|---|---|---|---|---|
| ZL3b-A | 10,672 | 3,398 | -0.2327 | -0.6759 | -0.6192 | -0.5120 |
| ZL3b-B | 22,782 | 4,876 | -0.7055 | -0.6846 | -0.5894 | -0.5201 |
| IT2a-A | 10,534 | 3,468 | -0.1795 | -0.6736 | -0.6127 | -0.5112 |
| IT2a-B | 22,584 | 4,932 | -0.6777 | -0.6825 | -0.5910 | -0.5188 |

## Unstated steps
| step | T974's convention | choice made before reading | effect of the choice on C |
|---|---|---|---|
| `<->`, `<~>` | removed, so the words on both sides join | split | manuscript up to .024 (IT2a-A) |
| page and locus patterns | numbered folios only, no `/` position | any page, `/` too | ZL3b-B -.7055 to -.7070 |
| Bible header | read from `<text` | whole file | French and Dutch up to .003 |
| Bible entities | left encoded | decoded | French up to .002 |
| H1 continued words | T942's filter drops them and the fragment above | kept | H1 up to .029 |

Each effect is measured by reverting that step alone (`ablation.csv`).

Settled by the plan's text or without effect: `.` and `,` split words, a non-plain word is
dropped, first bracket alternative, stretch start, log base, rank ties.

## Things the plan does not say
* **Joined words.** The plan says drawing marks are excluded. The code deletes the mark and
  glues the two words around it, for example `ol<->o` (`dl/ivtff/ZL3b-n.txt:66`). T848, whose
  parse the plan names, does the same.

  | cell | joins | share of tokens | types, joined / split |
  |---|---|---|---|
  | ZL3b-A | 522 | 4.9% | 3,398 / 3,198 |
  | ZL3b-B | 220 | 1.0% | 4,876 / 4,754 |
  | IT2a-A | 547 | 5.2% | 3,468 / 3,243 |
  | IT2a-B | 213 | 0.9% | 4,932 / 4,813 |

* **fRos.** The page pattern drops the rosette foldout, 37 ZL3b-B tokens
  (first line `dl/ivtff/ZL3b-n.txt:5307`).
* **H1.** The text is not the plain reader's tokens. T942's filter cuts it from 84,374 to 79,001
  words. It drops line-first words never seen mid-line, among others.

With the joins split, ZL3b-B stays past the French Bible (-.7059 against -.6866) and IT2a-B
stays inside it (-.6751 against -.6851). H1 does not set the natural minimum either way.

## What ran
`nice -n 10 python3.14 -B scripts/t1003_recount.py DL MEDDL results/t1003`, about 8 s. A second
run with `-I` into another folder was byte-identical.

* `plan.md` was committed before any count, and `phase1/` before T974's code or CSVs were opened.
* `checks.csv`: both phases, each row with the file and line of the expected value.
* `ranks_<cell>.csv`: the rank-frequency lists. `inputs.csv`: input hashes.
* The transcriptions are `dl/ivtff`, byte-identical to the copies T974 reads.
* The H1 reader is rewritten in the script, not imported. No T974 script is imported.
