# T1382 plan: independent recount of T196 (issue #985)

Written before any count. `t193_200.py` and its imports have not been opened, imported or run.
Read so far: issue #985, the T196 section of `results/t193_200.md`, T196's task row, F198.

## Setup

- Machine surface-laptop-4, one process, below-normal priority, Python 3.10.0 standard library.
- Data: `voynich-log/dl/ivtff/ZL3b-n.txt` and `voynich-log/dl/bible/Latin.xml`.
- Ledger checkout at 9855c17d; solver commit 73d38a1c (not used by this recount).
- Scripts: `scripts/t1382_recount.py DL OUT` (blind first pass), `scripts/t1382_compare.py DL OUT`
  (after the reviewed code is read). Two runs must be byte-identical.

## Blind first pass (my choices for steps the row does not state)

- Pages are the `<f..>` headers in file order. Language is the header's `$L`.
- Loci of type P. A paragraph runs from `<%>` to `<$>`; a page change also closes it.
- Comments `<!..>` and tags are dropped; `<->` and `<~>` split words; `[a:b]` reads `a`; `.` and `,`
  split words; apostrophes are deleted; only words that are all a-z are kept.
- `{..}`: braces removed and letters kept (committed loaders). The reading that deletes the
  letters (before T796) is run beside it.
- Page turn: two pages adjacent among pages with paragraph text, same language, last paragraph of the
  first and first paragraph of the second both 20 words or more.
- JS: base 2, on relative word frequencies. Value of a text: mean over its page turns.
- Null: 200 draws of 300 pairs; a pair is the last paragraph of one page and the first paragraph of
  another, both pages drawn at random among that language's eligible paragraphs, pages different.
  Seed `random.Random` with a string per text. p = (1 + draws with mean <= observed) / 201.
- Latin: lowercase letter runs of the verses in order; five 40-word paragraphs a page; 299 pages, a
  number I fit to the published 298 page turns, so that count is not an independent check for Latin.

## Deciding rows (12) and tolerances

| Row | Target (A, B, Latin) | Kind | Matches if |
|---|---|---|---|
| Page turns | 101, 68, 298 | exact | equal |
| JS across the turn | .822, .805, .779 | exact | rounds to the 3 printed digits |
| Null mean | .870, .889, .866 | draw | diff <= 4 * sqrt(2) * SE_own + .0005 |
| p | .005, .005, .005 | draw | diff <= the floor tolerance below |

- SE_own of a null mean = sd of the 200 draw means / sqrt(200). SE_target = SE_own (200 draws both).
- The target p sits at the floor 1/201 (0 hits). With h own hits, pbar = (0 + h + 1) / 402,
  SE = sqrt(pbar (1 - pbar) / 200) for each run, tolerance 4 * sqrt(2) * SE + .0005.
  At h = 0 that is .0204.
- Calls that must follow: continuity in A and B (p < .01) and the Latin control passes (p < .01).

## Judging

- First the blind pass, pushed as it stands. Then read the reviewed code, adopt its convention for each
  unstated step, list each in `unstated.csv` with its measured effect, and judge under those.
- If the logged values reproduce only under the pre-T796 brace reading, judge under it and report the
  committed loader's values beside.
- supported: all 12 rows match and the calls follow. refuted: a row fails under that reading, with a
  concrete case. undecided: a check cannot run.
- Negative control: the compare step must flag at least one JS row when each last paragraph is paired
  with a first paragraph ten pages on.
- Exploratory, no verdict: a null with as many pairs per draw as the text has page turns, since 300
  pairs a draw give a narrower null than a mean over 101 or 68 turns.
