# T1514: recount of T685 (#1117)

Written before any count. It recounts T685 (F770): the y, t and ch shares at the start of later
paragraph lines, per hand, in ZL3b-n and IT2a-n.

## Exposure

- Read: issue #1117; `results/t685/` reports only (README.md, plan.md, gate.md, tables.md); the
  T668 and T632 reports and plans; the T685, T668 and T632 task rows; finding F770.
- No t685, t668 or t632 script, log or import has been read or run.
- One ledger search also printed rows outside that list: F705, F715, F721, F736, F742, F780, F800,
  F1087, F1157, F1164, F1338, F1422, F1426, F1429 and F1447. F1338 says T632's ZL reader joins words
  across `<~>` and treats words outside a-z as unreadable. F1429 says T668's call depends on reading
  only pages with a Currier `$L`. F1157 names T685's method.
- The T685 reports print the target values, so the recount is not blind to them.
- The recounter has read the helpers `zl_lines`, `vx.py`, `mx.py` and `fold.py` for other tasks.

## Parse steps

1. Read each IVTFF file as UTF-8. A page header `<fN> <! ...>` gives `$L` and `$H`.
2. Keep pages whose own header has `$L` A or B. The hand is ZL3b-n's `$H` for that page name, in
   both readings. A hand that is missing or not a digit is unassigned: pooled counts only.
3. Keep loci whose type letter is P (`@P0`, `+P0`, `*P0`, `=Pt` and the like).
4. Remove `<!...>` comments. `<->` and `<~>` separate words. Remove every other `<...>` tag.
5. `[a:b]` takes the first alternative. `{...}` keeps its contents. Split words on `.`, `,` and
   space. A readable word is all a-z. Other words are dropped.
6. Lines with no readable word are dropped.
7. A paragraph starts at a new page, at a locus marked `@` or at `<%>`. Every line but a paragraph's
   first is a later line.
8. The opening is the first readable word. An initial is y, t or ch at the start of a word.

## Counts

- Per reading, hand (1-5) and initial: later lines, opens, tokens (all readable words on later
  lines with the initial), share, expected count (sum of k/n), expected share, z, and the exact
  inclusive Poisson-binomial tail from integer convolution. Upper for y and t, lower for ch.
- Pooled ZL: tokens, opens and expected count over every later line (A and B, any hand). The
  planted change in share is (opens - expected) / (2 x tokens), used for both readings.
- Lines left out of the hand tables.
- Gate, per reading, hand and initial, `Random(685)` restarted, 20 trials: each line starts from
  its sorted words; the first word is exchanged with a uniform position; the count is moved by the
  pooled change times the cell's tokens, rounded half up in magnitude; lines are sampled without
  replacement among those that can move it; the opening is exchanged with a uniform word of the
  needed kind. An impossible move is a miss. Detected means p < .01. 16 of 20 makes a cell testable.
- Exact detection and false-call probabilities: the weight of starting counts whose moved count is
  attainable and has p < .01, with the planted move and with no move.
- Verdict per reading and initial: untestable under two testable hands; shared if every testable
  hand has p < .01; one hand's if exactly one has p < .01 and the rest p > .05; else mixed.

My draw order may differ from T685's, so trial counts are compared by tolerance.

## Tolerances

- Lines, tokens, opens, shares, expectations, SDs, shifts, z, exact p and exact probabilities:
  the recount must lie within half a unit of the target's last printed digit (inclusive, so
  either rounding of a tie passes).
- A bound such as "p < .01": the recount must satisfy it.
- Trial counts out of 20 (detected, false): |own - target| <= 20 x 4 x sqrt(SE_t^2 + SE_o^2) + 0.5,
  with SE = sqrt(p(1-p)/20). Where either p is 0 or 1, both SEs come from
  pbar = (hits_t + hits_o + 1)/42.
- A gate outcome (testable or not) that differs only because a count within tolerance crosses 16
  is a match. The verdict is then reported under both.
- My code uses no set or unsorted dict order, so no hash-seed sweep is needed for my values.

## Which rows decide

Deciding: every number in F770; every value in the hand table of `tables.md` and in the pooled
calibration, exclusion and power-gate tables of `gate.md`; README.md's two tables; the gate
outcomes; the six verdicts.

Not deciding: the per-trial table "All shuffled counts" in `gate.md`, since each row is one draw of
one generator order. It is compared after T685's code is read, to see whether it reproduces.

## Call

supported if every deciding row passes. refuted if one fails, with the case. undecided if a check
cannot run.

Steps that only T685's code settles are listed in `unstated.csv` after the counts are pushed. The
call is then made under the code's convention, with these counts kept beside.
