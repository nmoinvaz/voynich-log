# T828 plan: does the page-turn echo have a direction, at a gate with power?

Issue 431. Frozen before any run; `plan.sha256` holds this file's hash and `score` refuses to run if it changed.
Seed Random(828). `scripts/t828_direction.py` is T827's script (`results/t827/plan.md` has the units, definitions,
statistic D, sign-flip null with 10,000 draws, one-sided p, plant and scramble construction) with these changes only.

## Rule

- ZL3b V0 and IT2a each at alpha .05.
- control-failed: a control below fails. untestable: a gate below fails.
- supported: D > 0 with p <= .05 in both readings.
- refuted: p > .10 in both readings (both gates passed, so the plant would have been found).
- undecided: anything else.

## Gates (1,000 copies of the real pages, per reading; calls only, no real D printed)

1. Plant: T827's 5% forward plant called at .05 in at least 800 of 1,000.
2. Scramble within section and hand: called at .05 in at most 70 of 1,000.
3. Reversal: D flips sign exactly.

## Controls (before any manuscript D)

1. Copying generator over T795's 20 texts (2,692 transitions in T827): D > 0 with p <= .05. Its value was seen in T827,
   so this shows only that the test can see a generator. The stored 53-transition text is dropped.
2. Latin cut into pages as T207 did, transitions inside a book: not called (D <= 0 or p > .05).

Beside, no call: within-page offset (T827's, ZL +6 and IT2a +4 seen), T808 Table 14 and Table 15 page orders, ZL3b V1
(T813 second branch), quire joins, splits by language and section.
