# T1382: independent recount of T196 (topic carry across page turns)

**Verdict: supported.** All 12 deciding values match and the three calls follow, under the conventions
of the reviewed code for the steps the task row leaves open. Some of those steps matter: under my blind
choices the Voynich page-turn counts were 100 and 62, not 101 and 68. The continuity call held in every
reading run.

## Deciding rows (judged reading)

| Text | Row | T196 | Recount | Tolerance | Result |
|---|---|---:|---:|---:|---|
| Latin | page turns | 298 | 298 | 0 | pass |
| Latin | JS across the turn | .779 | .7792 | .0005 | pass |
| Latin | null mean | .866 | .8656 | .0017 | pass |
| Latin | p | .005 | .0050 | .0204 | pass |
| A | page turns | 101 | 101 | 0 | pass |
| A | JS across the turn | .822 | .8222 | .0005 | pass |
| A | null mean | .870 | .8697 | .0019 | pass |
| A | p | .005 | .0050 | .0204 | pass |
| B | page turns | 68 | 68 | 0 | pass |
| B | JS across the turn | .805 | .8051 | .0005 | pass |
| B | null mean | .889 | .8891 | .0022 | pass |
| B | p | .005 | .0050 | .0204 | pass |

No null draw reaches an observed value: the closest is .040 above it (A). All 20 further seeds pass all
12 rows (`seeds.csv`).

## Blind first pass

Written and pushed before the reviewed code was opened (`blind/`, commit 1c415d9b). Five rows fail:
A turns and null mean, B turns, JS and null mean. `checks.csv` lists each differing page turn as
file:line.

## Unstated steps

`unstated.csv` lists every convention taken from the code, and `toggles.csv` the effect of undoing each
one alone. Two go beyond parsing:

- The row says "the last paragraph of page i ... both >= 20 words". The code takes the last paragraph
  *of 20 words or more*, skipping short ones. The page's own last paragraph gives 100 and 62 turns. I
  judged this as unstated.
- "Random cross-page pairs" are any two paragraphs from different pages, not a last against a first
  paragraph. The position-matched reading misses the A and B null means (.861, .853).

## Exploratory, no verdict

10,000 draws with as many pairs as the text has page turns (`size_matched.csv`). "Any paragraphs" is
T196's null. "Position matched" draws a last paragraph against a first paragraph of another page; it was
my blind choice, and is run here under the judged parsing.

| Text | JS across | Any paragraphs | Position matched | Change in the gap |
|---|---:|---:|---:|---:|
| Latin | .779 | .866 | .867 | +1.8% |
| A | .822 | .870 | .860 | -19.6% |
| B | .805 | .889 | .853 | -43.5% |

- Every p stays at the floor (1/10,001), so continuity holds against either null.
- Part of the logged Voynich gap comes from which paragraphs sit at a turn, not from the turn. A last
  and a first paragraph of unrelated pages are already closer than two arbitrary paragraphs. Latin shows
  no such effect. Whether position vocabulary or paragraph length causes it was not separated.
- The logged B gap (.084) is well above A's (.047). Position matched, they are .048 and .038.

## Negative control

Each last paragraph paired with the first paragraph ten pages on: JS .857 (Latin), .848 (A) and .810 (B).
The check flags all three.

## Run

Python 3.10.0 standard library, one process, below-normal priority, surface-laptop-4. About 17 minutes
for the compare step.

    python3 -I -B scripts/t1382_recount.py DL OUT/blind
    python3 -I -B scripts/t1382_compare.py DL OUT > OUT/summary.txt

`DL` is the ledger checkout's `dl` folder.

## How independent

- `t193_200.py` and its imports were not opened, imported or run before the blind pass was pushed.
- Before the plan I had also read my handover notes from two earlier recounts, which describe the shared
  `zl_lines` loader, and summaries of related issues. `plan.md` does not say so. The blind choices did not
  follow those notes: they split at `<~>`, kept apostrophe words and read fRos.
- The judged conventions were chosen after reading the code. Their agreement shows that my own code
  reproduces the values under them, not that they are the right reading.
- The blind Latin page count was fitted to the published 298.
