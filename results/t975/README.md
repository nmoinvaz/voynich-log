# T975 · independent recount of T965

**Supported.** T965's locator-target census reproduces exactly, by file, locator and page. All 54
checks have no failing case. T965's own call, `refuted`, follows from it: CD2a exceeds 1%.

| Edition | Relative locators | Correct | Wrong | No entry before | Failures | Rate |
|---|---:|---:|---:|---:|---:|---:|
| FG2a | 3,818 | 3,801 | 17 | 0 | 17 | 0.45% |
| CD2a | 2,059 | 2,016 | 41 | 2 | 43 | 2.09% |
| ZL3b | 4,384 | 4,384 | 0 | 0 | 0 | 0.00% |
| IT2a | 4,352 | 4,350 | 2 | 0 | 2 | 0.05% |
| GC2a | 4,375 | 4,373 | 2 | 0 | 2 | 0.05% |

f49v gives 26 of CD2a's 43 failures, all with `=`. The other pages give 17 of 2,033 (0.84%).
Every failure has a missing target, and ZL3b prints all of them.

## How independent

`scripts/t975_recount.py` was written from the README and the rule and comments on #568. It was
committed at 1d344b59 before T965's scripts and CSVs were read. The README's totals were already
visible, so their match is not blind. The per-page, per-locator and per-failure rows were not seen
before the recount. The recount was not changed afterwards.

`scripts/t975_compare.py` then compares the rows with T965's `summary`, `pages`, `locators`,
`exceptions`, `zl_targets`, `bang`, `call` and `gate` CSVs, in file order, and with the README's
tables and claims. It adds T965's extra columns using the recount's parser. A mutant that carries
the preceding entry across pages is caught at CD2a's 2 page-initial rows.

## Unstated steps

The README and the rule on #568 do not fix these. T965's code convention is listed and followed
in the comparison. Some also appear in T965's `plan.md`, which the recount did not use. None
changes a unit or failure count. Counts are in ZL3b/IT2a/GC2a/FG2a/CD2a order, from
[unstated.csv](unstated.csv).

| Step | T965 convention | Count | Effect |
|---|---|---|---|
| Pages with no unit in the page table | listed with zeros | 4/3/3/0/0 | rows only |
| Rate with no unit | blank (locators counted here) | 0/1/0/3/2 | rows only |
| Rate format | percent, 6 decimals | | exact counts decide |
| `!` target and `!` predecessor | counted separately | 0/1/1/0/0 `!` loci | 0 units |
| `found_other` column | units with a missing target printed elsewhere | 0/2/2/17/43 | equals failures |
| Edition order in `found_in` | ZL IT GC FG CD | | string only |
| Target of number 1 | look up number 0 | 0/0/0/0/0 such loci | none |
| Correct link | preceding record is the target record | 0/0/0/0/0 repeated keys | none |
| Page names | `f` then word characters | 0/0/0/0/0 others | none |
| Empty locus text | counted | 0/0/0/0/0 | none |

## Not recomputed

T965's gate (digests against T442, T962 inventories, fixtures, the renumbering mutant) is outside
this rule. Its page, locus and unique-key totals do match. The input digests in
[inputs.csv](inputs.csv) match `results/t442/sources.md`.

No decoding was attempted.

## Replay

Python 3.10 standard library, one process. Both scripts set below-normal priority on Windows.
Two runs gave byte-identical CSVs.

```sh
DATA="$HOME/Source/voynich-log/dl/ivtff"
python3 -I -B scripts/t975_recount.py "$DATA" results/t975
python3 -I -B scripts/t975_compare.py "$DATA" results/t965 results/t975
```
