## T478 plan: a scribe who reads the next word before he ends the current one

Written before any arm was scored on a trait. Texts of p .25, .5 and 1 were not scored when this was written. Two
runs of p 1 (A) were made earlier for the reader control only (reader recovery, byte comparison). No trait of any
generated arm was computed.

### Hypothesis (the scribe's process)

A 15th-century scribe copies his exemplar one word at a time. He reads the next word of the exemplar before he
finishes the current one. He never looks further than one word. The end of one word and the start of the next are
one pen movement, so he may bend the end he is writing toward the start the next word will get.

T595's pair already picks the next word's first glyph from the end just written (the junction chart). It never bends
an end toward what follows. The question: does a one-word lookahead supply traits the pair misses and were never
fitted to (T606: 2 of 27 met), without costing the traits it was fitted to?

### The habit, exactly

Generated text only; the Voynich is touched only as the target the T606 scorers compare to. Base: `scripts/t595_two_scribes.py`,
imported unchanged (T535's scribe for section A, T581's for B), seeds 980-984.

At each unit the scribe spells (one or two plaintext letters, one cipher word in A; one or two half-units in B), the
spelling step in `scripts/t478_look.py` does this, with chance p (own random stream, `look <seed>`):

1. The scribe's usual spelling is drawn first, so every T595 random draw is taken as before.
2. His tables allow a set of spellings for the unit: T525's `allowed(unit, rule)`, the same set his card habit already
   chooses from. `rule` is the table his junction chart gives after the glyph just written, when his junction draw hits
   (peeked, not consumed).
3. For each allowed spelling, take its last glyph g, class c of g (`y n l r other`), the table `TAB[c]` the junction chart
   gives for that class, and the first glyph f the next unit would get from that table. The pair is (c, f).
4. The pair's commonness is W(c, f): how many units of the plaintext the chart sends from class c to first glyph f, on the
   tables now on the desk. A class whose table is not on the desk gives 0.
5. He takes the spelling whose pair is most common. Ties keep the usual spelling if it is among them, else the
   first in the table order (heavier cards first). With chance 1-p he keeps the usual spelling.

The next unit is the next element of the plaintext list, never across a line break he cannot see: he assumes it
follows on the line. The final-glyph modifier of T466 (chance .25) acts afterwards, as in T595. In B a unit can sit inside a longer written word
(the pen lifts by chance); the habit acts on the unit's end whether or not the pen lifts there. Nothing is tuned.

Arms: p .25, .5, 1; p 0 is T595 itself. Sections A and B; seeds 980-984 (no seed replaced, none added).

### Scoring (T606's scorers unchanged)

- 12 fitted traits: the T448 keys edge, R, reset, wordmi, near, oneedit, halves, drift, types, MF, CV, Rlast, met per seed
  by `T448.misses` against the Voynich values in `results/t595/runs_{A,B}.json`.
- 27 unfitted rows: T606's traits and bands (`scripts/t606_pair_scorecard.py`: `book`'s calls, `judge`, `band`, `voynich`), median over
  the five seeds per row. A row is met when `judge` says met. A drop and A jump stay descriptive and uncounted.
- T583's file is loaded from `rev/t583_interior_y_origin.py` instead of git revision c19e0b4, by replacing the one
  `git show` call at import. T606's file is not edited.

### Reading of the issue's rule (the wording is ambiguous; fixed here)

The pair itself misses fitted traits on single seeds (A: near 3 of 5 seeds, halves 3 of 5; B: wordmi 3 of 5, halves
4 of 5). "Keeps all 12 on >= 4 of 5 seeds" cannot mean the plain count, or the pair would fail it too. So per (section,
trait), with n0 = seeds the pair meets and n = seeds the arm meets:

- the arm **keeps** the trait when n >= min(n0, 4);
- the arm **loses** the trait when n <= n0 - 2 (it misses it on 2 or more seeds beyond the pair);
- otherwise it **slips** (one seed worse).

Decision, per arm, with R = unfitted rows met and R0 the pair's count (recomputed from the p 0 texts):

- **Favored**: some arm keeps all 24 (section, trait) cells and has R >= R0 + 3.
- **Refuted**: every arm loses at least one cell or has R <= R0.
- **Undecided**: otherwise.

Also reported, deciding nothing: the strict reading (every trait met on >= 4 of 5 seeds in both sections), which the
pair itself fails.

### Beside, not deciding: L

L = information (bits) between the last glyph of word i and the rest of word i+1 after its first glyph, given that first
glyph, plug-in estimate, in-line pairs only. z = (L - mean)/sd over 200 shuffles of the rests among in-line words
with the same first glyph (random stream seeded 478). Reported for the Voynich (ZL, A and B, the lines of
`scorecard.structure`), the pair (p 0) and each arm, every seed.

Calibration: Latin Bible poured into the Voynich's lines of each section as T448's "Bible plain" does. Latin as is
must give z < 2. L planted: for each in-line pair with a next word of two or more letters, with chance .5 the last
letter of word i becomes one of e, m, s, t, r chosen by the alphabetical index of the next word's second letter,
mod 5. The planted text must give z >= 5. If either fails in either layout, L is reported as uncalibrated.

### Controls, run first (output kept even if one fails)

1. p 0 equals T595's ten texts (lines and layout) byte for byte.
2. Every text of every arm reads back to its plaintext at >= 98.5% with no spelling shared between letters, no entry
   edge changed, no word beyond its limit (T595's `sound`).
3. L calibration as above.
4. T606's scorers on `results/t595` texts reproduce T606's row statuses and medians (`results/t606/t606.json`), and the
   Voynich values equal T606's reported values.

Controls 1, 2 and 4 failing: control-failed, no verdict. Control 3 failing: L is uncalibrated, the verdict stands.

### What would show the habit is real, or not

Favored needs both a gain (3 more unfitted rows) and no loss. A one-seed slip on any of 24 cells blocks favored, so
seed noise alone can block it; that is accepted and reported as undecided, not as support for the pair. Refuted is
the case where each arm either costs a fitted trait on 2 seeds or leaves the unfitted count where it was. The
evidence can deliver both: p 1 rewrites about half of the spellings' ends (A: .49 of tokens), so the texts differ.

### Reported beside the verdict

Share of tokens with more than one allowed spelling, ending glyph and ending class, and with a different pair count,
per section (p 0 text and p 1). Share of tokens whose spelling the habit changes. Per-trait n0 and n per arm. Anything
chosen after the numbers are seen is labeled exploratory.
