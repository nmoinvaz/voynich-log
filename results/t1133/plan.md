# T1133 plan: independent recount of T463's slot-grammar shares

Written before any count. Solver not used (`git log -1 --format=%h -- solver` = 1498cdd; VOYNICH_APPROX unset).

## Hypothesis
The shares in results/t463/t463_slots.md (ZL3b and GC2a, whole text and Currier A and B) follow from the rule in
results/t463/plan.md when rebuilt by someone who did not write T463.

## What favors it, what refutes it
Favors: my counts equal T463's in every gating cell below. Refutes: any gating cell differs, under either the
a-priori reading of the unstated steps or the reviewed code's convention (both are run and both are reported; the
verdict is taken under the reviewed convention, as the task says). Undecided: a check cannot run.
Strongest alternative: the printed shares hold only through parse choices the plan never states (so a reader
following the plan alone gets other numbers). Both outcomes are possible here; this is what the a-priori run tests.

## Inputs
- `dl/ivtff/ZL3b-n.txt`, `dl/ivtff/GC2a-n.txt` (data). GC2a rendered to EVA with the `GC` table of
  `results/t442/t442b_tables.json` (data file named by T463's plan), unit by unit, one GC character per lookup.
- Controls only: Zattera's concordance files (data, `;c` lines), read as text. No code of his is read or run.
- T463's README and plan are the only T463 inputs before the counts are written. T463's JSON and scripts are read
  only after `results/t1133/counts_apriori.json` exists, to fix the reviewed convention for unstated steps.

## Rebuilt rule (from T463 plan)
1. Loci: every `<fX.N,...>` line (paragraph, label, circle, ring, radius, fRos). Header lines give `$L`.
2. Text cleanup: `<!...>`, `<%>`, `<$>` removed; `<->` splits; `[a:b]` takes `a`; `{x}` keeps x; `@nnn;` makes the
   token unreadable. Split at `.` and `,`.
3. EVA to Slot, in order: `ckh cfh cth cph` to `K F T P`; `ch sh` to `C S`; `eee ee` to `B E`; `iii ii` to `U J`.
4. Readable: every character in `oeEBCSyadiJUkKlrstTnqpPmfF`. Else dropped.
5. Slots 0..11 walk (alphabet as in unstated step U1). Regular if the string is used up. Separable: not regular,
   consumed part and remainder each longer than 1, remainder regular by the same walk. Unstructured: the rest.
6. Tokens = readable tokens; types = distinct readable strings. Shares of each.
7. A and B from the page's `$L`; types counted inside each subset. GC2a uses the `$L` of the same folio in ZL3b.
8. Verified separable (secondary column): min(count(part1), count(part2)) >= count(word).

## Controls (run first, kept whatever happens)
C1 classifier on his concordance Slot file `;c` lines: counts 27,114/3,249/954 tokens and 2,617/1,892/596 types.
C2 converter: my EVA to Slot on his EVA file `;c` lines gives the same token multiset as his Slot file.
C3 floor: shuffled glyph units inside readable tokens (seeded, 20 reps) cut regular tokens by >= 30 points.
If C1 or C2 fails the ZL3b and GC2a counts are not scored (control-failed). C3 is exact-mean-free (Monte Carlo,
seeded); only its pass/fail depends on draws, and the margin is wide.

## Gating cells (fixed now)
For each of ZL3b all, A, B and GC2a all, A, B: token N, type N; token shares regular, separable, unstructured; type
shares regular, separable, unstructured; all to one decimal (round half up on exact fractions). Also split-token
totals and the readable percentage for the two whole-text rows (39,026 / 97.6; 40,701 / 97.5). 54 + 4 cells.
Secondary, not gating: verified separable type share (scope of the part counts is unstated; U10).
The hypothesis' named cells are a subset: regular tokens, regular types, A and B regular tokens.
Verdict: supported if all gating cells match; refuted if any differs (case: row, cell, mine vs T463, plus a concrete
token difference when one can be isolated); undecided if a control cannot run.

## Unstated steps (a-priori reading; the reviewed convention is added to README after the recount)
| ID | Step | A-priori reading |
|---|---|---|
| U1 | Per-slot alphabet | not in plan; taken from the reviewed code (only the constant read, nothing else): q s d / o y / l r / k p t f / S C / K P T F / e E B / s d / o a / i J U / d l r m n / y |
| U2 | Walk: glyph choice inside a slot | the one glyph equal to the next character; one char per slot at most |
| U3 | Conversion replace semantics | `str.replace`, left to right, non-overlapping, in listed order |
| U4 | `<~>` | removed without splitting |
| U5 | Other `<...>` tags (`<@H=2>`) | removed without splitting |
| U6 | Nested `[{x}:@n;]` and `[a:b]` with `.` or `,` inside | markup resolved before splitting; first alternative |
| U7 | Pages with no `$L` | in whole text, in neither A nor B |
| U8 | GC2a unit tokenization and unmapped | one char per lookup; char absent from table or mapped to `?` makes the token unreadable; markup resolved before lookup |
| U9 | Empty strings after cleanup | dropped, not counted as tokens |
| U10 | Counter for verified separable in A and B | the counter of the subset being scored |
| U11 | Locus line pattern | any `<f...,...>` line with text; lettered loci and fRos included |
| U12 | Control file parse | text after the tab, same cleanup; token unreadable if any char outside the Slot set |
| U13 | A/B share of tokens that are split vs readable | A and B counts are readable tokens |
| U14 | `!` in his EVA concordance file (control 2 only) | not in plan. First run (a-priori, `!` unreadable) gave C2 FAIL: 31,317 vs 30,729 tokens, extra tokens such as `ar`, `y` in the Slot file. Amended after seeing that: `!` is an alignment filler and is deleted in control 2 only. ZL3b and GC2a text has no `!` outside `<!...>`. Exploratory. |
| U15 | Spaces left after tag removal (`otedy <!pond>` in his EVA file) | not in plan. Run 2 of C2 left 2 tokens only in the Slot file (`otedy`, `qotedy`, f75v.54 and f75v.56) because the trailing space made the token unreadable. Amended after seeing that: whitespace is deleted, not a separator. No effect on ZL3b or GC2a (no spaces after tag removal). Exploratory. |
