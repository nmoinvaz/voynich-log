# T1454 plan (#1057): T671's line-drift call on equal samples

Written before any T1454 count.

## Rule (from the issue, word for word)

> **Rule (fixed before running):** Follow-up of a recount, Python standard library only; measure, do not decode. Use T671's own T3 measure and line handling (scripts/coords.py, as T1444 reviewed it) and the committed reader. N = the shortest of the three streams' token counts, at most 12,000; cut each stream to its first N tokens in reading order. Report N, each text's overlap ratio, and the distances from the Voynich to Macer and to the gazetteer. The call holds if the Voynich is nearer Macer; it fails if it is nearer the gazetteer; a tie within .01 is undecided. Exploratory, labeled as such: the same over 20 contiguous windows of N tokens at evenly spaced starts in each stream, reporting the share of windows on each side. Run twice; outputs byte-identical.

## Streams

- Measure and reader: `drift`, `as_words` and `gazetteer` from `scripts/coords.py`, and `voynich()`
  and `latin()` from `scripts/fold.py`, imported unchanged.
- Data: the research checkout that `coords.py` reads. `ZL3b-n.txt` (SHA-256 bf5b6d4a..., the same as
  the ledger's `dl/ivtff` copy) and Macer's `vers.tsv` (SHA-256 0726ba29...), which `dl` does not hold.
- A token is a word `as_words` keeps: readable words for the Voynich, letter runs for Macer, names and
  numbers for the gazetteer.
- Reading order: pages in the order the reader returns them, then lines, then words.
- The gazetteer is generated whole (seed 3, names drawn from all of Macer), then cut.

## N and the cut

- N = min(Voynich count, Macer count, gazetteer count, 12,000).
- Each stream keeps its first N tokens. The line that crosses the limit is truncated. Page and line
  boundaries are kept.

## Judging

- r = `drift(cut pages)`: mean Jaccard of lines 1 apart over mean Jaccard of lines 6 or more apart,
  same page.
- dM = |rV - rM|, dG = |rV - rG|, on unrounded ratios.
- Undecided if |dM - dG| <= .01. Otherwise the call holds if dM < dG and fails if dG < dM.

## Exploratory windows

- For a stream of L tokens, window i (0 to 19) starts at token floor(i (L - N) / 19). The first starts
  at 0 and the last ends at L. A window keeps page and line boundaries and truncates its end lines.
- Window i of the three texts is judged together by the rule above: 20 calls, shares of holds,
  fails and ties. Windows overlap, so they are not 20 independent samples.
- They do not change the call.

## Checks

- Full streams must give the committed `coords_result.md` overlaps (1.22, 1.18, 1.57) to 2 decimals.
- The Voynich's first 12,000 tokens must give T1444's 1.42.
- A second reader and overlap routine, copied from my T1444 recount, must give the same Voynich ratio
  on the same cut, and the same ratio from the Macer and gazetteer lines.
- Unstated choices are reverted one at a time and listed in the README.

## Already known

- `coords_result.md` shows all three streams hold at least 12,000 tokens, so N should be 12,000.
- The Voynich's ratio on its first 12,000 tokens (1.42, T1444) and the full-stream ratios were seen
  before this plan. The Macer and gazetteer ratios on cut streams were not.

## A conflict in the issue

The rule says to use `coords.py`'s measure and the committed reader. The runner paragraph says not to
import the reviewed task's scripts for the recomputation. I follow the rule, which is frozen and
specific, and the coordinator's message asks for the import. The second routine above covers the other.

## Run

Python 3.10.0, standard library, `python3 -I -B`, one process, below-normal priority. Run twice.
Ledger at d3bfa55d, solver 73d38a1c (not used).
