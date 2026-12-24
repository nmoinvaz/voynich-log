# T1771 plan: is a word's first i dotted by whether the previous word ended in a minim letter?

Issue #1377. A new test, not a recount. Written before any value below was computed.

## What had been seen

The minim class and the decision rule come from the issue. Related values are already public from
T1766, on the same corpus:

* across the space, initial `i`/`ı` goes with the previous word's last letter (V .29), and
  `results/t1766/shares.tsv` gives the pooled dotted and dotless counts by that letter. They show
  more dotting after `m`, `n` and `u` than after `a`. That pooled direction is therefore known;
* with the word held and expanded words left out, T1766's post hoc test over all previous letters
  gave p .115.

The minim-against-other value with the word held has never been computed, nor has the inside-word
reference.

## Data

Nuremberg Letterbooks, books 2 to 5, Zenodo 13881575 v1, CC-BY 4.0 (Mayr et al., Sci Data 12, 811,
2025, doi:10.1038/s41597-025-05144-z). Copy at `~/Source/voynich-log/dl/t1762_nuremberg`;
`shasum -a 256 -c SHA256SUMS` passed. Text comes from `TextLine` `TextEquiv`s only. No script calls
the solver (solver commit 73d38a1c).

## Loader (`scripts/t1771_load.py`)

Pages, lines, writers, books, words and linking are T1766's (`t1763_load.pages`, `graphemes`):
a line needs one `writerID`; a line id found in two letter files is dropped; `<ex>` is removed; NFC;
a token holding `<del>`, `<gap>` or `<note>` is not a word and no pair crosses it; a token with no
letter is skipped and pairs cross it. Case is kept.

Choices the issue leaves open:

* **A word with an expan** is a token holding any written or expanded character of an `<expan>` (or
  its 4 misspelled `<expand>`s), or an `<ex>` outside one. T1766's post hoc flagged `<ex>` only.
* **A token that is only an expansion** (no written letter) breaks the link: the previous written
  word has no last letter there. T1766 joined across it.
* **First-letter unit:** the first letter's code point is `i` (dotted) or `ı` (dotless), the word has
  no expan, and a linked previous word is on the same line. Precomposed accented letters are not
  units.
* **Previous letter:** the last written letter of the previous word, NFD base, lowercased. The
  previous word may hold an expan.
* **Minim:** `m n u i ı`. Anything else is other.
* **Word key:** the written word (letters and combining marks, case kept), with the first letter `ı`
  written as `i`.
* **Inside-word unit:** every `i` or `ı` after a word's first letter, last letter included, in a word
  with no expan. Its preceding letter is the one before it in the word. Its word key writes every
  `ı` as `i`, so one stratum holds all positions of a spelling.

## Statistic and null (`scripts/t1771_mh.py`)

Strata: word key x writer x book. Mantel-Haenszel log odds ratio of a dotted `i` after a minim
letter against after other. Positive means more dotting after a minim letter. A stratum with one
class or one form adds nothing to it.

Null: 10,000 permutations of form within strata, `random.Random(1771)`, strata in sorted order.
Two-sided: p = (1 + draws with |log OR| at or above the observed) / 10,001. If one Mantel-Haenszel
sum is zero the log odds ratio is infinite; if both are, the test is undefined.

## Order and gates

Each step is committed and pushed before the next.

1. **Counts** per writer and book, form and class margins only (`counts.tsv`, `loader.tsv`).
2. **Positive reference**, inside words. p must be below .001.
3. **Size check.** 1,000 copies with no effect. At most 20 may give p below .01.
4. **Power forecast.** 1,000 copies with a planted log odds ratio of .4. At least 970 must give p
   below .01.
5. **Score** the first-letter units, only if 2 to 4 pass.

### Copies

Each copy keeps every stratum's class and form totals and redraws only how many dotted units fall
after a minim letter, from Fisher's noncentral hypergeometric with odds exp(shift). Copy `k` uses
`random.Random('1771 copy <shift> <k>')`. Because the totals are kept, a copy's permutation null is
the score's own, so every copy is tested exactly as the manuscript will be: the same 10,000 draws.

If the forecast fails, the smallest shift in steps of .05 at which 970 copies pass is reported, and
the manuscript is not scored.

## Decision

On the first-letter p:

| p | verdict |
|---|---|
| below .01 | supported: the dotting habit crosses the space |
| above .05 | refuted |
| otherwise | mixed |

The sign does not enter the rule, as the issue has it. A p below .01 with a negative log odds ratio
would be reported as supported under the rule and against the hypothesis' direction, both said.

Control-failed if step 2, 3 or 4 fails, or a test is undefined; the manuscript is then not scored.
Undecided if the checksum fails or two full runs are not byte-identical.

## Not deciding

* the odds ratio beside the inside-word one;
* each writer, with its own permutations;
* the previous letter in full: for each with 50 units or more in strata that can move, the dotted
  count against the stratum's share, and its odds ratio against all other letters;
* first-letter units after a previous word with an expan left out. T1766 found such words end in a
  letter from inside the word;
* the inside reference without word-final letters, as T1766 cut it.

## Determinism

No set is iterated. Scripts run with `nice -n 10 python3.14 -I -B`, at most 2 processes. `-I` ignores
`PYTHONHASHSEED`, so each run has a random hash seed. A second full run into a scratch folder is
compared byte for byte.
