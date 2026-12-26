# T1841: a decipherer that treats word spaces as uncertain

Issue #1449. Follows T1831 (#1439, F1922). Build only: this task logs no verdict.

## Why

T1831's window reached no decision because none of its 40 noisy controls read .80 of letters (highest .734). Each noisy
control is a clean control with T1806's space moves (`scripts/t1806_bench.py`, `noisy`): 8.08% of spaces taken out and
6.49% of words split at a random glyph, the Currier B rates at which the transcriptions disagree
(`results/t1802/counts.csv`, row `all,B`). gibbs_t1818 takes every space as given, so a word run into its neighbor or cut
in two cannot be read. The manuscript's own spaces are uncertain in the same way.

## What changes

`gibbs_t1841` is a copy of `gibbs_t1818` with three changes.

1. **A prior per split.** A problem may carry a `Z` section after `W`: a table of log priors, then one class per split
   of every word type in order. Without it, each split's prior follows `q` as before.
2. **Splits may repeat a unit or hold two units of one role.** The split move counts a repeated unit's tokens and two
   units sharing a role and letter correctly. `tests/exact.rs` checks the sampler against the enumerated posterior on a
   problem with both cases. Breaking the shared-letter count raised its total variation from under .01 to .25.
3. **Fresh units.** A split move tries every letter for at most two units that no other word holds in a split of one
   or two units, and for at most one in a split of three or four. A split over that limit is tried only as it stands,
   so the move can keep it.

On a problem without a `Z` section and with splits of at most two units, the binary's reports are byte-identical to
gibbs_t1818's in `solve` and `two` modes. That was checked on three window problems (a noisy control, a manuscript
cell, a generated decoy) with a short schedule.

`scripts/t1841_space.py rebuild` rewrites a window problem from its `lines.json` with these splits of each written word:

| split | units | log prior |
|---|---|---|
| one whole unit | W | ln(one) + ln(1 − q) |
| a prefix and a suffix | P S | ln(one) + ln(q) |
| a lone prefix, or a lone suffix | P, or S | ln(half) |
| two words, cut where both halves occur as written words | W or P S, then W or P S | ln(join) − ln(n − 1) + each half's ln(1 − q) or ln(q) |

With `per` = 1 − 0.0808 + 0.0649 written words per true word: join = 0.0808 / per = .0821; half = 0.0649 × q × e / per,
where e is the mean of 1/(n − 1) over the problem's words of two or more glyphs; one = 1 − join − 2 half. q stays at the
window's .5. n is the word's glyph count. These come from the measured rates and the problem's own word lengths, never
from a control's result. Alphabet, training text, schedule and seed are the window problem's own.

With only the one-word splits the rebuild reproduces a window problem's `U`, `Y` and `W` sections exactly (checked on
three problems).

## Development

On T1810's material only: the T580 tune cipher's first 8,414 words (Currier A's fit part), clean and with T1806's space
moves under the name `t1841-dev`, so its moves differ from every window control's. Old and new solver, 8 restarts each,
the window's schedule and restart seeds. Commands and numbers: `README.md`.

The window's 40 noisy controls are not run here. The follow-on task freezes the solver and builder, writes its own
plan, and then runs them.

## Changes after the development runs

Made on development ciphers alone, before any window control was run with the new solver:

* **A second development cipher.** The tune cipher proved harder than the window's controls (neither solver converged
  on its noisy copy), so a cipher made the way T1820 made its controls was added: T1806's generator on the Latin Bible's
  opening passage, which the training text and every control leave out, seed 1841, first 8,414 words.

* **Pair tokens.** Two neighboring written words whose joined form occurs as a written word elsewhere become one token,
  taken from the left so that no word is in two pairs. Its splits: the two words at the space (each W or P S), log prior
  ln(1 − space) + 2 ln(one) + each word's ln(1 − q) or ln(q); or one word (W or P S), ln(space) + ln(one) + its
  ln(1 − q) or ln(q). space = 0.0649 / per = .0660, the chance that a written space was put inside a word. The rebuilt
  `lines.json` lists a pair as one word; the glyphs of every line are unchanged.
* **The cut filter stays strict.** Allowing a cut when only one half occurs as a written word was tried (builder 2) and
  dropped: it nearly tripled the splits and no noisy restart converged.

The frozen builder is builder 3.
