# T1794: does T213's junction step bring the copying scribe closer to the Voynich?

**Verdict: refuted.** With the junction step at beta 2, the copying scribe misses more of the 26 traits in both sections: 19 against 13 in Currier A, 16 against 13 in Currier B. The gate passed 8 of 8, and the verdict holds under hash seeds 0 to 4.

Rule: [plan.md](plan.md). Every trait by model and section: [tables.md](tables.md). Data: [manuscript.json](manuscript.json), [gate.json](gate.json).

![Traits missed by model and section](misses.svg)

## Deciding values

M is the number of the 26 traits missed in 3 or more of seeds 11 to 15.

| section | M copying | M combined | supported needs | refuted needs | reading | M junction only (beside) |
|---|---:|---:|---|---|---|---:|
| A | 13 | 19 | combined ≤ 11 | combined ≥ 13 | refuted | 16 |
| B | 13 | 16 | combined ≤ 11 | combined ≥ 13 | refuted | 16 |

## Gate

Planted targets written by the scribe itself. All 8 passed under each of the five hash seeds.

| section | target | seed | M copying | M combined | M junction only | reading | bar | result |
|---|---|---:|---:|---:|---:|---|---|---|
| B | combined | 98 | 14 | 0 | 7 | supported | supported | passed |
| B | combined | 100 | 12 | 0 | 7 | supported | supported | passed |
| B | copying | 98 | 1 | 11 | 13 | refuted | refuted | passed |
| B | copying | 100 | 4 | 12 | 13 | refuted | refuted | passed |
| A | combined | 98 | 11 | 5 | 6 | supported | supported | passed |
| A | combined | 100 | 14 | 3 | 3 | supported | supported | passed |
| A | copying | 98 | 3 | 13 | 15 | refuted | refuted | passed |
| A | copying | 100 | 4 | 12 | 15 | refuted | refuted | passed |

## What the step fixes and breaks

A trait is fixed if copying misses it and combined does not. It is broken in the reverse case.

| section | fixed | broken |
|---|---|---|
| A | none | `repetition_immediate_rapport`, `R`, `wordmi`, `halves`, `G`, `U_space` |
| B | `S`, `U_space` | `repetition_immediate_rapport`, `suites_repetees_rapport`, `debut_de_ligne_bits`, `fin_de_ligne_bits`, `sens_ordre_des_mots_ecart` |

## The junction traits

Medians of seeds 11 to 15. ✗ marks a miss.

| section | trait | manuscript | copying only | copying + junction |
|---|---|---:|---:|---:|
| A | edge | .119 | .061 ✗ | .334 ✗ |
| A | R | .084 | .068 | .319 ✗ |
| A | U_space | .039 | .022 | .104 ✗ |
| A | S | at least .25 | 0 ✗ | 0 ✗ |
| B | edge | .225 | .064 ✗ | .392 ✗ |
| B | R | .138 | .068 ✗ | .314 ✗ |
| B | U_space | .078 | .019 ✗ | .115 |
| B | S | at least .25 | 0 ✗ | .50 |

- At beta 2 the step overshoots this scribe's edge excess: 2.8 times the manuscript's in A, 1.7 times in B. Copying alone undershoots it.
- Copying alone matches U_space in A. The issue's "misses the glyph memory across the space" holds in B only.
- `mots_existants`, `formes_existantes`, `types_par_mot`, `types`, `entropie_signe_suivant_bits`, `edge` and `drift` are missed by both deciding models in both sections.

## Hash seeds and reruns

- `gate.json`, `gate.txt`, `manuscript.json`, `manuscript.txt` and `selftest.txt` are byte-identical between parent hash seeds 0 and 1.
- Only `sens_ordre_des_mots_ecart` was computed under hash seeds 0 to 4. It moves by at most .0036 in B and .0072 in A.
- No manuscript count changes with the seed. One gate count does: copying's M on the A copying target at seed 100 is 4 or 5. Its reading stays refuted.
- The manuscript step's model texts and traits equal the gate's.

## Commands

All runs under `nice -n 10`, Python 3.14, 2 workers. `t1794_run.sh` runs each step under `PYTHONHASHSEED` 0 and 1, then `cmp`s the outputs.

| command | exit |
|---|---:|
| `git diff faf679ab -- scripts/copyjunction.py` (empty) | 0 |
| `scripts/t1794_run.sh selftest <scratch>` | 0 |
| `scripts/t1794_run.sh gate <scratch>` | 0 |
| `scripts/t1794_run.sh manuscript <scratch>` | 0 |
| `python3.14 -B -s scripts/t1794_report.py manuscript` | 0 |

## Limits

- The junction step reads the section's own last-to-first ratio and first glyphs, so edge, R, S and U_space are partly built in. The step still misses edge and R in both sections.
- T287's settings were tuned on Currier B's S79 measures.
- A model text has one paragraph per page. The manuscript keeps its paragraphs.
- `G` and `removed` read the first 11,000 words of each text.
- The verdict is about beta 2 on this scribe. It does not test other strengths.
- The gate shows the rule tells these two models apart. It does not show either is near the manuscript: copying misses 1 to 4 traits against its own text and 13 against the manuscript.

## What the plan got wrong

Nothing that changes a value or a reading.
