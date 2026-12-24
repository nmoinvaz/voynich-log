# T1625 plan: do labels choose between twins like line starts?

Issue #1228. A new test, not a recount. A label is one word written beside a drawing, with no travel
along a line. T1607 found `ch`, `o` and `t` words further right inside a line than their `sh`, `qo` and
`k` twins. If that is a habit of the hand's place on the line, labels choose like the first mid-line
words. If it belongs to the order of the text, labels match no line position. No decoding: forms are
counted.

Written and pushed before any position or label share by form. "Choice" marks a step the issue leaves
open.

## What is known before any value

The twin list ([pairs.md](pairs.md), pushed first) leaves ch/sh and o/qo with no twin in IT2a. So at
most one pair, t/k, is decidable there, and the issue's rule gives `undecided` whatever t/k shows. The
controls and t/k are still run and reported. No bar is lowered to let a pair in.

## Inputs

| File | Use |
|---|---|
| `dl/ivtff/IT2a-n.txt` | deciding |
| `dl/ivtff/GC2a-n.txt`, rendered in EVA with `results/t442/t442b_tables.json` | exploratory |

## Units

- **Paragraph lines:** as T1607. Loci of type `P` with locator `@` or `+`. A word with `?`, `!` or a
  high code is dropped. Lines keep at least 4 words. Mid-line words are all but the first and last.
- **Labels:** loci of type `L`, matched with T094's pattern, every word of the locus, `a` to `z` only.
  Choice: T094 and T198 read ZL3b with this pattern; here it is applied to IT2a and GC2a. Words are
  split and dropped as in the paragraph lines. Choice: a locus with several words gives several label
  tokens. The share from one-word loci is reported, not deciding.
- **Twins:** T1607's. `ch...`/`sh...`, `o...`/`qo...`, and a word with `t` against the same word with
  one `t` turned to `k`. A twin enters if each form has at least 5 label tokens and 30 mid-line tokens
  in that transcription. A word in two twins counts in both, as in T1607.
- **Thirds:** a mid-line word at index i of an n-word line (0-based) has rightwardness i/(n-1), as in
  T1607. Choice: left third is rightwardness up to 1/3, right third 2/3 or more, both ends included.

## Statistic

For each twin: the A-form share (`ch`, `o` or `t`) among labels, left-third tokens and right-third
tokens. Choice for "token-weighted over twins": each twin's three shares are weighted by its label
tokens, the same weight for all three, so that the three figures have one mix of twins.

```
L = (label share - left share) / (right share - left share)
gap = right share - left share
```

A twin with no left-third or no right-third token is left out of all three shares.

**Bootstrap (choice of details):** 1,000 resamples, with replacement, of all pages that hold a paragraph
line or a label, `random.Random(1625)`, the same resamples for every pair and draw. Weights and shares
are remade in each. The interval runs from the 25th to the 975th smallest L. A resample with no usable
twin or a zero gap counts as minus infinity for the low end and plus infinity for the high end.

## Controls, run first

For each pair with a twin, 20 draws of each kind. Every label token of a twin is replaced by a mid-line
token of the same twin, drawn with replacement from the left third or from the right third, and stays on
its page. Seeds are `1625:<transcription>:<left or right>:<pair>:<draw>`. Each draw gets the same
bootstrap interval.

- Left draw passes: the interval includes 0 and excludes 0.5.
- Right draw passes: the interval includes 1 and excludes 0.5.
- The pair needs at least 18 of 20 in each. Otherwise it is undecided and its label L is not computed.

A pair with no twin is undecided without a control.

## Decision rule

A pair is **decidable** if it has a twin and passes both controls. Choice: one twin is enough; the issue
names no minimum.

| Verdict | Condition, IT2a only |
|---|---|
| undecided | fewer than 2 decidable pairs, or a gap under +.02 in a pair |
| supported | otherwise, at least 2 decidable pairs with L below 0.5 and an interval excluding 0.5 |
| refuted | otherwise, at least 2 decidable pairs with L at or above 0.5 and an interval excluding 0 |
| mixed | otherwise |

Choice: "a gap under .02 in a pair" is read as written, so one such pair with a twin makes the whole
verdict undecided. The gap is signed, from the unresampled data. The other reading, that only that pair
drops out, is reported if it differs.

## Reported, not deciding

- Label tokens per pair, form and section (the page header's `$I`), for all twin-shaped label words and
  for the twins that enter.
- All mid-line tokens' L (where a label that matched the paragraph average would fall).
- L from one-word label loci only, for pairs that pass their control.
- GC2a, by the same steps.

## Commands

Python 3.14, standard library, one process, `nice -n 10`.

```
python3.14 -I -B scripts/t1625.py pairs   <dl>
python3.14 -I -B scripts/t1625.py check   <dl>
python3.14 -I -B scripts/t1625.py control <dl>
python3.14 -I -B scripts/t1625.py score   <dl>
bash scripts/t1625_repeat.sh <dl> <scratch>
```

The control is committed before `score`. Each output is made again and compared byte for byte, under
`PYTHONHASHSEED` 0 to 4.
