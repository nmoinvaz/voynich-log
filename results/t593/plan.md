# T593 plan: section A's scribe follows the chart less often

Issue #209. Written and committed before any T593 text was generated or scored.

This is not a blind design. A's coupling on four tables was seen to stay at +.20 to +.23 against +.138 (T591).

## Hypothesis (the scribe's process)

The scribe is T581's: the Latin Bible, a deck, a short chart and four tables on the desk. At each word junction he looks
at the last glyph he wrote and follows the chart with chance q, else draws a card. The claim is that section A's scribe
followed the chart less often than B's (q A below .50). A's coupling then falls into band while his other traits hold,
and B is unchanged.

## Where q is passed (read from the code, nothing edited)

- `scripts/t489_fusion.py` line 12: `Q = {"A": .5, "B": .7}` (module dict, `F.Q`).
- `scripts/t489_fusion.py` line 52, `text()`: `place(U.UNITS["Latin"], Q[L], seed, f)` hands q to the scribe.
- `scripts/t546_final_pen_lift.py` line 133, `recover()`: `read_line(ln, F.Q[L])` tells the reader the same q.

T581 passes no q of its own. T593 sets `F.Q` inside the worker before each text, A to the arm's q and B to .70, and
asserts that the scribe and the reader see the same dict.

## Settings

T581's scribe at x .5, p_h .025, imported from `t581_runon_less_lift.R`, no edits.

A grid: q in {.50 (as is), .40, .30, .20, .10}. B: q .70 always.

## Seeds

- Fit: section A, seeds 480-482, all five q.
- The issue's refutation test reads "4/5 fit seeds", but 480-482 are three seeds. So q .10 alone is also run on seeds
  483 and 484, used only for that test. The pick uses 480-482 for every q.
- Verdict: A at the chosen q and B at .70, seeds 970-974.

## Pick rule (fit seeds 480-482, medians)

Eligible: `gates.py` edge excess within 20% of Voynich A and `gates.py` singletons within 15%. Among eligible cells,
the fewest median T448 misses; ties by the smaller sum of the two relative errors, then the higher q. Split share is
reported and not used (it depends on sample size; T592 is running). Types are not used.

If no cell is eligible there is no chosen q, so favored cannot be reached. The verdict seeds then run at the q with the
smallest max(edge error / .20, singletons error / .15), ties to the higher q, and are reported as deciding nothing.

## Controls, run first

1. q .50, section A, seed 910, set through T593's own code path, reproduces `results/t581/A_seed910` (lines and layout)
   byte for byte, with the recorded reader share.
2. The reader recovers at least 98.5% of the letters of the control text and of every later text. Also, as T581: no
   shared spelling, no changed edge, no written word over 3 half-units.
3. The setting reaches the scribe: seed 910 at q .10 differs from the control text.

A failing control is control-failed: it is reported, and no text is compared with the Voynich.

## "B byte-identical to T581's scribe on the same seeds"

B seeds 970-974 are generated twice. Once by T593's path (`F.Q` set to A = chosen q, B = .70) and saved to
`results/t593/`. Once by T581's own path (`t581_runon_less_lift.R.run` in a fresh worker that never writes `F.Q`), into
a temporary folder. Lines and layout must match byte for byte.

## Decision rule (issue #209)

"Edge and R in band" are the T448 edge-MI and R traits, as T581 counted them. Types are T448 types per 10k and
singletons the `gates.py` share, each against Voynich A.

- **refuted**: at q .10 the T448 edge trait is missed from above on at least 4 of the 5 fit seeds 480-484. The run stops
  after the fit stage; no verdict seed is generated.
- **favored**: at the chosen q, on seeds 970-974, A has edge and R each in band on at least 4 of 5 seeds, median types
  and median singletons within 10%, median misses at most 2, and B is byte-identical.
- **undecided** otherwise.

Also reported, deciding nothing: edge excess, edge MI, R, types, singletons, length CV, split share, h2 (characters and
glyphs), near-repeat excess, all 12 traits, per-seed misses, reader share.

## Can the evidence go both ways?

Yes. Following the chart less should lower coupling, but by how much is not known: the deck alone, the hand's habit and
the fused spelling also tie neighbors. Fewer chart draws change which tables are used, so types, singletons and the
other traits can leave band.

## Abstaining

Seeds are not replaced or added beyond those above. A text with no unambiguous spelling is recorded as undecodable; an
undecodable verdict text means favored cannot be reached, and an undecodable q .10 fit text counts as not above band.
Anything chosen after seeing results is labeled exploratory.

Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.
Run: `PYTHONHASHSEED=0 nice -n 10 python3 -P -s -B`, at most two processes.
