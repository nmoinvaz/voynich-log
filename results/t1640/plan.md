# T1640 plan: do paragraph-opening lines make the down-page drift?

Issue #1243. A new test, not a recount. Measure only. Written and pushed before any value it judges. The code
is `scripts/t1640.py`, which calls `scripts/t1615.py` for the pairs, D, the null, the plant, the gate and the
verdict. "Choice" marks a step the issue leaves open.

## Hypothesis

T1615 found on IT2a that `ch` and `o` words sit lower on their page than their `sh` and `qo` twins, and `t`
words higher than their `k` twins. A paragraph's first line is a display line (F151). If display lines make
these values, they vanish without them. If the scribe's choices change down the page, they hold.

## What has been seen

- T1615: every value on IT2a and ZL3b, with first lines kept. No GC2a line rank.
- T1600 and T1607: GC2a mid-line positions and twin lists. No GC2a line rank.
- GC2a, IT2a and ZL3b: locus, locator and paragraph-mark counts.
- Before this plan, a loader check: GC2a mid-line type counts give T1607's three twin lists exactly (19, 23
  and 25 pairs). Counts only.

## Inputs

| File | SHA-256 |
|---|---|
| `dl/ivtff/GC2a-n.txt` (deciding) | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `dl/ivtff/IT2a-n.txt` (exploratory) | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `results/t442/t442b_tables.json` | `c3a7a4e5f382b04fd6eca78a1aa630454816b2e3113a8ed472a1e41adb917eab` |
| `scripts/t442_ivtff.py` | `891631a3cdc7d6f02ad65fe59d47fb049d6e8b665bbf850e5f937fa78b529717` |

The two `results/` and `scripts/` digests are of the files in this checkout.

## Loader

- Paragraph lines: loci with locator `@` or `+` and a type starting `P`, as in T1615.
- IT2a words: T1615's reader, unchanged.
- GC2a words: T1600's reader, as T1606 and T1607 used it. Each v101 unit is rendered in EVA with the T442b
  `GC` table. A word is dropped if its rendering or its v101 text holds `?`, or its v101 text holds `!`.
- Words split at `.`, `,`, `<->` and `<~>`. `[a:b]` reads `a`.
- A paragraph-opening line carries `<%>` or has locator `@`. Choice: this is T1623's first line. The `@`
  lines without `<%>` (9 in GC2a, 2 in IT2a) start a new text block.
- Choice: a page enters with at least 8 paragraph lines, opening lines counted, so the pages are those of
  T1615's rule. The opening lines are then removed. A page with fewer than 2 lines left has no rank and is
  dropped.
- Line rank is k / (n - 1) over the lines left, in file order, 0 first and 1 last.
- Tokens are mid-line words (not first, not last) of lines with at least 4 words.

## Pairs, statistic and null

- Twin pairs as T1615: `ch` / `sh`, `o` / `qo`, `t` / `k`, each twin with at least 30 tokens. Choice: the
  tokens are those left after the opening lines go. Lists are committed before any line rank is computed.
- A glyph pair with fewer than 5 twin pairs is undecided and is neither controlled nor scored.
- D is the sum over twin pairs of (nA + nB) x (mean rank of A - mean rank of B), over the sum of (nA + nB).
- Null: 1,000 random orders of the whole lines left on each page, `random.Random(1640)`.
- Direction: `ch` and `o` are expected lower (D above 0), `t` higher (D below 0). Each test is one-sided in
  that direction. For `t` / `k` the code reverses each page's lines, which changes only the sign of D, so
  one gate and one score serve all three pairs.
- A pair passes q99 when its D in the tested direction is strictly above the 990th smallest of the 1,000
  null values, and q95 above the 950th.

## Controls (scored first, per pair and per file)

- Base copy: the lines left, shuffled whole within each page.
- Plant: T1615's swap of mid-line A tokens with mid-line non-twin words on a later line, probability set so
  that D in the tested direction averages .05 over 200 copies. Choice: for `t` / `k` the plant therefore
  moves `t` words up the page, to a D of -.05.
- Positive: at least 18 of 20 planted copies exceed the q99 of their own 1,000 line orders.
- Negative: at most 1 of the same 20 copies without the plant does.
- A glyph pair that misses either bar is control-failed and its D is not computed. Choice: the other pairs
  are still scored, as the issue grades the gate per pair. Seeds are strings starting `1640:`.

## Decision (GC2a)

| Result | Verdict |
|---|---|
| at least 2 of 3 pairs pass q99 | supported: a down-page drift without display lines |
| no pair passes q95 | refuted |
| anything else | mixed |

- A pair not scored may have shown anything. The verdict stands only if it is the same in every case.
  Otherwise it is undecided, and with no pair scored it is control-failed.
- IT2a runs the same steps and decides nothing.
- A supported result would not say why the forms move. A refuted one would not show that display lines
  make T1615's values unless GC2a with first lines kept shows them.

## Reported, not deciding, no gate

- D with first lines kept: with its own pair list (T1615's rule as it stands) and with the deciding list.
  On IT2a the first of these must give T1615's D, which checks the code.
- D with the deciding list under three other readings: only `<%>` opens a paragraph; a page's first line and
  a line after `<$>` also open one; a page needs 8 lines after the removal.
- GC2a with `!` words kept, since `!` is a v101 `sh` shape and the loader drops it.
- The share of `p` and `f` among the gallows letters `k t p f` (benched ones included) in all kept words, by
  fifths of line rank, with first lines and without, and in opening lines against the others.

## Runs

One process at below-normal priority, Python 3.10 standard library.

```
python -B -s scripts/t1640.py check
python -B -s scripts/t1640.py pairs   <dl>
python -B -s scripts/t1640.py control <dl>
python -B -s scripts/t1640.py score   <dl>
bash scripts/t1640_repeat.sh <dl> <scratch> <python>
```

The first run is under `PYTHONHASHSEED=0`. The repeat remakes every output under seed 4 and compares byte for
byte, and remakes `score` under seeds 1 to 3. No value is meant to depend on set order.

## Stop

Stop and report on any bug. No bar changes after a value is seen.
