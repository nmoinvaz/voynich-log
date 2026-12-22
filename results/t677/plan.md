# T677 · Do the opening pairs appear in poured text or in a copying generator? (#280)

Written before any pair count on a panel text. Measurement only, no solver.

## Texts

T389's panel, imported from `scripts/t389_panel.py` with its seeds.

- Stage 1, poured into the Voynich's ZL lines: Latin, Italian, German, Hebrew and Greek
  Bibles, Pliny, Dioscorides, Apicius, Sworn Book, Chant, Timm (re-cut), Naibbe, Mantua 1401,
  Tranchedino.
- Stage 2, own lines: Dante, Regimen, Hymns, Timm (own lines), Gibberish.

`paras.json` holds each text's line openings by paragraph, coded (`scripts/t677_prep.py`).
A paragraph is the panel's line block: a new one at a start flag or a page change. On the
Voynich this gives T658's 712 paragraphs.

The Regimen pages and the Gaskell and Bowern samples were not on this machine. Both were
fetched again from the sources named in T387 and T458. The sample archive's SHA-256 matches
T458's. The loaded sizes match T389's logs for every text.

## Classes

Per text: its 11 commonest line-opening symbols, counted over all lines, plus other. Bench
gallows count with their gallows, as in T658. Ties go by symbol name. A symbol is what the
panel treats as one glyph.

## Counting

T658's functions, imported from `scripts/t658_pairs.py` and `t658_screen.py`.

- Blind first: middle lines are sorted. First, second and last lines of a paragraph stay.
- A pair of different classes is eligible at exact expected count 5 or more.
- Exact counts within paragraphs. Two-sided p, doubled smaller tail. BH at .05 per text.
- T658's displacement amendment. It hides only shortages, so excess counts do not depend on it.

## Power gate, per text, before any observed count

T658's `power`, unchanged: Random(658), each eligible pair planted alone at 1.70 times its
mean, 20 draws. A text passes if at least 16 pairs are found in at least 16 of 20. A text
that fails is reported and set aside: it is not scored.

Beside, no gate: 20 unplanted shuffles per text (Random(677)) with the number of calls.

`gate.json` and `gate.md` are committed before any score.

## Score and verdict

Count per passing text the excess pairs: BH passes above expectation.

| Outcome | Reading |
|---|---|
| No passing text has 3 or more | Voynich-specific against the panel |
| Timm (own lines) has 7 or more | shared with a copying generator |
| Else | mixed |

If Timm (own lines) fails the gate, the second row cannot be read and that is said. If no
text passes there is no verdict.

## Controls and beside

- Voynich ZL3b, GC2a and IT2a through the same code with T658's classes and pair list. ZL's
  list must equal T658's frozen one. Counts, BH values, the 51 powered pairs and the seven
  replicated pairs must reproduce T658.
- Voynich ZL with the panel's class rule, so one Voynich row is coded like the panel.
- The panel has one reading per text. The seven are replicated in two readings, so the fair
  Voynich figure beside a panel count is one reading's excess count.
- Same-opening O/E at lag one, all same-page pairs (T586 pairs), per text and language. The
  Voynich must give .39 A and .58 B.
