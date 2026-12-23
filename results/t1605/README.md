# T1605: blind recount of T673

**Verdict: supported.** Under the conventions of T673's code, all 20 deciding values and all 200
cells of its report table match to the last printed digit. Gates V and L are both true, so the
call is control-failed, as in F752.

The values need T673's own loader, which deletes letters inside `{...}`.

## Values

| Value | T673 | Recount | Braces kept |
|---|---:|---:|---:|
| Voynich words | 37,958 | 37,958 | 37,858 |
| Voynich types | 8,247 | 8,247 | 8,376 |
| Voynich top 10 | 12.2% | 12.2% | 12.1% |
| Voynich H2 | 1.86 | 1.86 | 1.87 |
| Voynich same word twice | .79% | .79% | .79% |
| Latin types | 14,541 | 14,541 | 14,503 |
| Latin top 10 | 10.2% | 10.2% | 10.2% |
| Latin H2 | 3.25 | 3.25 | 3.25 |

"Braces kept" is the reading used since T796. Both gates and the call hold under it too.

No value is drawn at random, and none depends on set or dict order. So no standard errors or
hash seeds were needed.

## H2 range of the table controls

| Variant | All 18 | Without the 3 one-glyph-word rows |
|---|---:|---:|
| T673's H2 | 0 to 5.90 | .31 to 5.90 |
| H2 as conditional entropy | 0 to 5.90 | .34 to 5.90 |

The Voynich and Latin stay inside all four ranges, so the call does not rest on the default 0.

## Blind result

The blind counts (`blind.csv`, commit `b637532e`) do not reproduce T673. The Voynich had 38,835
words and 8,105 types, H2 2.11. `unstated.csv` lists each step the report leaves open, what the
code does, and what my choice changes. My code stays separate from T673's: `t1605_code.py` was
written from the conventions, and imports only my own blind script.

## Independence

- Before the blind push I read the issue, `base60_result.md`, the T673 row and F752. The issue
  quotes T673's values and T1516's H2 remark.
- A `tasks.csv` search also printed the start of the T1516 row, which repeats F752's values.
- A search for "Apulei" failed to skip the scratchpad. It listed file names only, including
  base60.py and t1516_check.py. No content was shown.
- I do not remember T673's code. `results/t1516/` was not opened.

## Latin input

T673 takes the Latin file as an argument (`base60.py:76`), and no file here records which one it
was. Apuleius is not in `dl`. I used
`~/Source/voynich-research/voynich_phase28/data/source_texts/latin.txt`, sha256
`b02e2bf8f01fc2b155e9e3ea9f7f99c39bafccca7ba9b4e5e5ad493743cbef6d`.

I picked it after the blind push because it gives 14,541 types. The other nine Latin cells then
match as well. The TEI XML beside it does not give 14,541.

## Slips in T673's files

None changes a deciding value. `slips.csv` lists the cells the first two would change.

1. `early/2026-12-18-scratchpad/base60.py:38`: the integer part is taken mod 60, so sin 90 = 60
   is written 0. Fixing it moves 3 cells.
2. `base60.py:48` and `:82`: the argument is written units first and the value high digit first.
   Writing both high first moves 11 cells.
3. `base60.py:14-15`: H2 is H(pairs) minus the entropy of all glyphs. That is not the conditional
   entropy, which gives 2.10 for the Voynich and 3.22 for Latin.
4. `early/2026-12-18-scratchpad/base60_result.md:1`: "37,958 words each" is wrong for the six
   sine rows, which have 27,000 or 10,800.

## Commands

Run on the macmini with Python 3.14, not on surface-laptop-4 with 3.10 as the issue says.

```
sh scripts/t1605_run.sh > results/t1605/run.log 2>&1    # exit 0
```

It runs both scripts twice with `python3.14 -I -B` at `nice -n 10`. The two runs are
byte-identical, and the blind output equals the committed `blind.csv`. `run.log` has each exit
code.

## Files

- `plan.md`: written before any count.
- `blind.csv`: the blind counts.
- `checks.csv`: every comparison, with the T673 file and line.
- `code.csv`, `variants.csv`, `h2_range.csv`: the recount and its variants.
- `unstated.csv`, `slips.csv`: effect of each step and slip.
