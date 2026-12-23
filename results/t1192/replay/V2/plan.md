# T790 plan: do three-word strings recur across pages beyond what word pairs make? (exploratory)

Issue #393, branch runs/i393-t790 from origin/main. Runner dh170. Frozen before the gate, the controls and any observed X. Script: `scripts/t790_phrase.py` (selftest, gate, control, score).

## Rule (issue body, with the fixes below)

Exploratory. No observed X has been computed. Before the rule was fixed I saw page, word and slot counts and null and planted draws on the real pages (seed 788, not the run seed); gate numbers there were 20 of 20 in every cell at plant rate .005.

* Readings: ZL3b-n and IT2a-n. Pages: `$L` A or B, `$Q` not T, at least 40 words in P lines. Words are the `[a-z]+` tokens of P lines after bracket variants, braces and tags are resolved; `.` and `,` split words.
* Stream: a page's words in line order with a line-break mark. A three-word string never spans a line break. Slots are the three-word windows without a break.
* X: the number of slots whose exact string also occurs on at least one other page of the same cell. Beside (no gate): repeats within a page, the sum over strings of occurrences minus one.
* Cells: pooled, A, B.
* Null: per page, a uniformly random Eulerian trail of its word-pair graph (same first and last word, same count of every word pair, same line breaks), built with Wilson's last-exit tree and shuffled exit lists.
* Bar: 95th percentile (linear) of 20 bases, `random.Random(790)` started fresh per cell (and per reading, text and cell for controls). The 20 unplanted bases come first, then the 20 planted. Present means strictly above.
* Plant: on each planted base, 15 strings are drawn from the base's slots over the whole cell, and each free slot is overwritten with probability .005 by one of them (non-overlapping, scanning left to right). Gate: planted X above the bar in 16 of 20, per cell and reading, committed before the observed X. A failing pooled gate makes the call untestable.
* Controls, required for the call: the page layouts (words per line, page order) filled with Latin Bible text and with Pliny books 20-27, each from a random start (wrapping), scored against its own 20 bases. Both pooled controls, in both readings' layouts, must be above their bars. Cell controls are reported beside.
* Timm's generator: skipped unless T686's lines suffice; not run here, reported as skipped.

## Fixes made while writing the script (the rule left them open)

1. "Strings from the page's own text" is read as strings from the cell's own pages, drawn once per base from all free slots, which is what the proposal's gate did. A string drawn per page would never recur across pages.
2. The call checks the controls before `absent`: a test that cannot see running language's phrases cannot call absence.
3. IT2a's pooled cell not above its bar, with ZL3b's above, reads mixed.
4. The controls use both readings' layouts. Bible words are `[^\W\d_]+` lowercased from the verse segments of `dl/bible/Latin.xml`; Pliny words follow T373 (a-z, j to i, v to u, notes, bibl and head removed).
5. A cell's control is not required for the cell's own call. Only the pooled controls are.

## Call (applied in this order)

1. untestable if a pooled gate fails in either reading.
2. control-failed if a pooled control (Bible or Pliny, either reading) is not above its bar.
3. absent if pooled ZL3b X is not above its bar.
4. mixed if pooled IT2a is not above its bar.
5. phrase memory if A and B are each above their bars (gate passed) in both readings.
6. one language's if only one of A or B is.
7. mixed otherwise.

## Order of work

1. Commit this plan, `plan.sha256` and the script. `selftest` passes and mutants fail it.
2. Run `gate` for both readings. It writes counts and gate files and never computes the observed X. Run `control` for both readings. Commit counts, gates and controls.
3. Run `score` (refuses unless the hash matches and every gate and control file exists).
4. Report with every table and one SVG. State that scaled bars proved lenient in T719 and T720 (Bibles clear them) and that the call rests on a 95th percentile of 20 bases.
