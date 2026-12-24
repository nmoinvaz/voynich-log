# T1788 plan (issue #1394)

Does a 15th-century writer's own spelling, in the Nuremberg Letterbooks as written, gain
word-to-word link under the merge that raises the Voynich's? A new test, not a recount. Measure
only. No Voynich text is read.

## Seen before this plan

* The issue's German Bible forecast (`results/t1776/explore.md`).
* A structure survey of the corpus, counts only: tokens per writer (9: 167,213; 1: 121,004;
  7: 79,281 tokens holding a letter), tokens with a struck, gap or note mark, and the character
  inventory. The corpus hashes passed.
* The whole gate and score path ran on made-up text (`scripts/t1788_selftest.py`).
* No link, G or type count of any Nuremberg text has been computed.

## Data and loader

* `~/Source/voynich-log/dl/t1762_nuremberg`, never committed. `shasum -a 256 SHA256SUMS` is
  `ff641b11ce684e06c899393a3b87bb873a03201ccbdba94cebd333e888b355f2`, and every listed file is
  checked before each step.
* Lines come from `pages()` in `scripts/t1763_load.py`, imported: TextLine text with editorial
  expansions dropped, lines with a single writer only, in its page and line order. A line ID that
  sits in two letter files is left out by that loader.

## Tokens

Steps the rule leaves open are chosen here.

1. A line is split at white space. A token with a struck, missing or note mark is dropped, and its
   neighbors become adjacent, as T1776 drops a Voynich word.
2. A token is lowercased, decomposed (NFD), folded with the loader's `PLAIN` table, and reduced to
   its letters (Unicode category L). This removes combining marks and punctuation inside a token
   without splitting it. A token with no letter left is dropped. `ꝛ`, `ɉ` and `ɟ` are not in
   `PLAIN` and stay letters of their own.
3. A word is a tuple of single letters. A written line is one line of words; pairs never cross it.

## Units

For each of writers 9, 1 and 7: that writer's lines in page order, cut into the first 5 disjoint
runs of 11,000 tokens. A line that crosses a run boundary is split there, so the one pair across the
boundary is lost.

## Statistic

* `link` and `cut` are copied unchanged into `scripts/t1788_lib.py` from
  `scripts/t1776_explore.py` at a5bf2c8f, with `runs`, which `cut` calls.
* G = link of the run after `cut(w, 9, 9)` / link before.
* Each `link` call gets a fresh `random.Random(1788)`, so before and after use the same 5
  permutations. G is undefined when the link before is at or below 0.
* `runs` collapses a doubled `e i l s t m n c p r f` only, as the explore script does. T1776's
  language arm collapsed any doubled letter; the rule names the explore script, so that is used.
  Its `sh` step never fires, since no unit is two letters.

## Controls, run and committed before any unplanted G

Both plant 3 spellings per word, fixed per word within a run, one chosen at random per token. Every
run of every writer is planted. The letters are drawn evenly from every letter in that writer's
folded tokens. Run i of writer w uses `random.Random("1788:<kind>:<w>:<i>")`.

| Control | Plant | Bar, for every writer |
|---|---|---|
| Positive (the issue's) | `scripts/t1776_explore_plant_german.py`: the first or last letter replaced; a word of 1 or 2 letters gets one appended | G at least 1.5 in at least 4 of 5 runs |
| Negative (added here) | A letter strictly inside the word replaced; a word of 1 or 2 letters is left alone | median G of the 5 runs below 1.30 |

An undefined G counts against a control.

* Positive control fails: **control-failed**, and no unplanted G is computed.
* Negative control fails: a gain would not be tied to edge spellings, so a result that would be
  supported is reported as **control-failed** instead. The unplanted G are still computed, and a
  refuted or undecided result stands. The issue has no negative control; this one can only take
  "supported" away.

## Decision

Each writer's deciding value is the median G of the 5 runs.

| Verdict | Rule |
|---|---|
| supported | at least 2 of the 3 writers at 1.30 or more |
| refuted | all 3 writers at 1.003 or less |
| undecided | anything else |

Abstain: **undecided** if any run of a deciding writer has an undefined G, or if the two runs of a
step differ. A writer with fewer than 55,000 tokens stops the script.

## Reported beside, not deciding

* As written without folding: lowercased graphemes, each letter keeping its combining marks, no
  `PLAIN` fold, punctuation dropped. The same tokens and runs.
* All writers pooled: every single-writer line in page order, every complete run of 11,000 tokens.
* 9-word chunks in place of lines: each writer's 5 runs, recut.
* Types and one-off share before and after the merge, per run, median per writer.
* Each writer's median G under shuffle seeds 1789 to 1792.

## Runs

Python 3.14 standard library, one process at `nice -n 10`. `scripts/t1788_run.sh gate`, then
`scripts/t1788_run.sh score`. Each runs its step under `PYTHONHASHSEED` 0 and 1 and compares the
JSON and Markdown byte for byte. No sum runs in set order.
