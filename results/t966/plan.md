# T966 plan

Issue #569. Committed before any text is scored against the Voynich values.

## Filed rule

A two-pass letter scramble of natural text, one key per line and one per page, matches at least one
of the 13 scorecard traits that neither of its single passes nor the plain text matches. T963's rule
and design, with a tie-safe drift rank.

## Choices the filing leaves open, fixed here

- Texts: `vx.bible` Latin, Italian and German. A layout takes the stream from word 0, B from word
  30,000, scaled by the mean length of its first 20,000 words, as `scorecard.py` does for its controls.
- The manuscript gives the layout only: line shapes and mean word length.
- Voynich values: `results/scorecard_targets.json` (T209).
- Alphabet: every letter of that Bible.
- Seeds 0 to 9. A seed sets the keys and the sampling seed of `scorecard.traits`. Plain text varies
  in the sampling seed only.
- Key stream of a pass: `Random(f'966:{level}:{pass}:{text}:{layout}:{seed}')`. A two-pass arm uses
  exactly the keys of its two single passes.
- Order: the line pass first, then the page pass.
- disk: 4 alphabets per pass and seed; each line or page takes one at random.
- swap: a random alphabet on the first page; each later page swaps the images of two letters.
- turn: each line draws k from 1 to 3; every word moves its first k letters (mod length) to the end.
- sort: a word's letters sorted by a random alphabet order. One fixed sort uses one order everywhere.
- Match: per seed, `scorecard.match`. R and the reset miss if that text's edge excess is under .02.
- Cell: arm, Bible, layout, trait. It matches if 8 of 10 seeds do.
- An arm meets a trait if both layouts match on the same Bible, for 2 of 3 Bibles.
- New trait: a two-pass arm meets it, and its line pass, its page pass and plain do not.
- Exclusive cell: a two-pass cell matches, and the same cell of both single passes and plain does not.
- Verdict, in order: control-failed (a gate check fails); supported (one new trait or more);
  undecided (no new trait, one exclusive cell or more); refuted (no exclusive cell).

## Gate

Committed before any scrambled arm is scored against the Voynich values. Plain, fixed-key and Timm
texts are controls and are scored in it, since the plant check needs them.

1. A fixed key scores identically to plain on all 13, for every Bible, layout and seed.
2. A full line key plus a page key (disk, swap) equals the composed line key, letter for letter.
3. A line turn then a page sort equals the page sort, letter for letter.
4. First-line gain, line-final shortening and last-line fill are equal to plain's in every arm.
5. Timm in place of a two-pass arm calls at least one new trait against plain. Timm is one text, so
   it meets a trait if both its layouts match.
6. The fixed-key text in place of a two-pass arm calls none.

## Beside, no verdict

End lock (T402) and h2 (T350) per arm. Core traits missed per arm against Timm's.

## Drift step

Changed in `t966_scramble.py` only. The shared code is not edited.

- Jensen-Shannon terms are summed with `math.fsum`, so equal distances are exactly equal.
- Ties take midranks, in the page-pair distances and in the page distances (Spearman's usual form).
- If every page-pair distance is equal, rho is 0, so p is 1.

The published Voynich values came from the old step. Only their drift yes or no is used here.
T483 saw rho move by at most .0004 with the hash seed, on texts with no per-line key.

## Seen before this plan

- The pilot in #566: plain and per-line full key on Latin, B shapes, 3 windows.
- T963's gate run: plain, fixed-key and Timm texts scored under the old drift step.
- Seed 0 under the new step: rho of plain and fixed-key text, and the share of tied page pairs under
  a per-line full key (99 to 100%). No scrambled arm was scored.
- T209's published misses of Latin, Italian and Timm texts.

## Run

```
S=scripts/t966_scramble.py
A="$HOME/Source/voynich-research $HOME/Source/voynich-log/dl/bible WORK $HOME/Source/voynich-log/dl"
uv run --no-project --with numpy --python 3.14 python -B $S $A gate   results/t966
uv run --no-project --with numpy --python 3.14 python -B $S $A arms   results/t966
uv run --no-project --with numpy --python 3.14 python -B $S $A report results/t966
```
