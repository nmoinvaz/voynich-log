# T965 · Relative locators in partial editions

**Refuted.** Using the previous printed entry fails on 2.09% of CD2a
relative locators. FG2a stays below the limit. The [rule](plan.md)
requires at most 1% failures in each.

| Edition | Relative locators | Correct links | Wrong links | No entry before | Failures | Failure rate |
|---|---:|---:|---:|---:|---:|---:|
| FG2a | 3,818 | 3,801 | 17 | 0 | 17 | 0.45% |
| CD2a | 2,059 | 2,016 | 41 | 2 | 43 | 2.09% |
| ZL3b | 4,384 | 4,384 | 0 | 0 | 0 | 0.00% |
| IT2a | 4,352 | 4,350 | 2 | 0 | 2 | 0.05% |
| GC2a | 4,375 | 4,373 | 2 | 0 | 2 | 0.05% |

Only FG2a and CD2a decide. Every [failure](exceptions.csv) involves
a missing numbered target. No target was present elsewhere in its
file's page order. All missing addresses occur in ZL3b. Neither the
printed predecessors nor the numbered targets included a
[record marked with an exclamation point](bang.csv).

## Why f49v matters

The [page counts](pages.csv) show that f49v accounts for 26 of
CD2a's 43 failures. All 26 use the `=` locator, which places the
record on the same line as its numbered predecessor. CD2a prints
the even-numbered P records there. Each corresponding odd number
in ZL3b is an L0 marginal sign from [T948](../t948/README.md).

For example, CD2a places f49v.4 after f49v.2. Its reference is
f49v.3, missing in CD2a. The shortcut would attach the text to
another P record. The first such record, f49v.2, lacks a previous
entry altogether. CD2a's other page-initial failure is f41v.2.

| CD2a scope | Relative locators | Failures | Failure rate |
|---|---:|---:|---:|
| f49v | 26 | 26 | 100% |
| Remaining pages | 2,033 | 17 | 0.84% |

This breakdown is descriptive. After scoring, a [ZL lookup](zl_targets.csv)
was added to identify the missing target types. The original tables
remained byte-identical. The [decision](call.csv) keeps all pages.

## Interpretation and replay

IVTFF 2.0 section 7.2(1) defines the reference by the previous
number. Resolve it by page and number minus one. If that key is
absent, keep the reference unresolved in that edition. An address
in another file establishes coverage only. The census measures a
risk in software using file order. It establishes no scribal or
transcriber error.

The [summary](summary.csv) and [locator table](locators.csv)
partition failures two ways. Wrong and no-link counts describe
the shortcut. Missing and elsewhere describe the intended target.
A blank rate denotes zero units. In the exception list, source
line fields count file lines from one. The found-in column lists
other editions that print the missing address.

The [gate](gate.csv) at 135ec4fc checked T442 hashes, T962
inventories, unique addresses and agreement of two locator
parsers. The [fixtures](controls.csv) caught deliberate renumbering.
The score checked every link again using positions in per-page
number lists. Both checks use the same parsed records. Both stages
replayed byte for byte.

Run from the branch root. Omit `--verify` to regenerate the chosen
stage. The score always verifies the committed gate.

```sh
DATA="$HOME/Source/voynich-log/dl"
nice -n 10 python3 -I -B scripts/t965_gate.py "$DATA" --verify
nice -n 10 python3 -I -B scripts/t965_score.py "$DATA" --verify
```

This synthetic mutation must exit nonzero at the skipped target.

```sh
nice -n 10 python3 -I -B scripts/t965_gate.py "$DATA" --mutate=renumber
```
